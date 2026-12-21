/* fake.c — a fake libcdio driver with configurable numbering, to test cdio_get_track_sec_count().
 *
 * Built inside the libcdio tree (private headers) against the sanitizer-instrumented libcdio.a.
 * Usage: fake STYLE LBAS
 *   STYLE  careful | careless : how the driver's get_track_lba op treats a track number
 *            careful  returns CDIO_INVALID_LBA outside F..F+N-1 and for everything but the leadout constant
 *            careless indexes a heap array of exactly N+1 entries with (track - F), no bounds check
 *   LBAS   normal | extreme   : the sector numbers in the array (extreme: INT_MIN/INT_MAX ones)
 * For every F in the grid, every N in the grid and every u_track 0..255 one child process calls
 * cdio_get_track_sec_count(). One line per cell on stdout:
 *   F N u first num last ret sanitizer
 * where sanitizer is "-" or "asan" or "ubsan" (any report in the child's stderr), and "first num last" are
 * what cdio_get_first_track_num(), cdio_get_num_tracks() and cdio_get_last_track_num() answered.
 * The first sanitizer report of each kind is also written to stderr, prefixed "EXAMPLE F N u".
 */
#ifdef HAVE_CONFIG_H
#include "config.h"
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#include <unistd.h>
#include <sys/wait.h>
#include <cdio/cdio.h>
#include <cdio/logging.h>
#include <sanitizer/asan_interface.h>
#include "cdio_private.h"

static int g_first, g_num, g_careless, g_extreme;
static lba_t *g_lba;

static track_t fk_first(void *env) { return (track_t) g_first; }
static track_t fk_num(void *env) { return (track_t) g_num; }

static lba_t fk_lba(void *env, track_t t)
{
  int idx;
  if (!g_careless) {
    if (t == CDIO_CDROM_LEADOUT_TRACK) return g_lba[g_num];
    if ((int) t >= g_first && (int) t < g_first + g_num) return g_lba[(int) t - g_first];
    return CDIO_INVALID_LBA;
  }
  /* careless: the leadout constant becomes first + num, then the table is indexed without a check */
  idx = (t == CDIO_CDROM_LEADOUT_TRACK) ? g_num : (int) t - g_first;
  if (idx < 0 || idx > g_num)
    fprintf(stderr, "BADIDX %d %d\n", idx, __asan_address_is_poisoned(&g_lba[idx]));
  return g_lba[idx];
}

static void log_quiet(cdio_log_level_t l, const char *m) { }

int main(int argc, char **argv)
{
  static const int Fs[] = { 0, 1, 2, 97, 99, 100, 170, 200, 255 };
  static const int Ns[] = { 0, 1, 3, 99, 100, 255 };
  int fi, ni, u, i;
  int shown_asan = 0, shown_ubsan = 0;

  g_careless = argc > 1 && 0 == strcmp(argv[1], "careless");
  g_extreme = argc > 2 && 0 == strcmp(argv[2], "extreme");
  cdio_log_set_handler(log_quiet);
  setvbuf(stdout, NULL, _IOFBF, 1 << 16);

  for (fi = 0; fi < (int) (sizeof(Fs) / sizeof(Fs[0])); fi++)
    for (ni = 0; ni < (int) (sizeof(Ns) / sizeof(Ns[0])); ni++) {
      g_first = Fs[fi];
      g_num = Ns[ni];
      g_lba = malloc((g_num + 1) * sizeof(lba_t));   /* exactly N+1 entries */
      for (i = 0; i <= g_num; i++)
        g_lba[i] = g_extreme ? ((i % 2) ? INT_MAX : INT_MIN + 1) : i * 100;
      {
        cdio_funcs_t funcs;
        CdIo_t *p;
        memset(&funcs, 0, sizeof(funcs));
        funcs.get_first_track_num = fk_first;
        funcs.get_num_tracks = fk_num;
        funcs.get_track_lba = fk_lba;
        static generic_img_private_t env; memset(&env, 0, sizeof(env)); p = cdio_new(&env, &funcs);
        for (u = 0; u < 256; u++) {
          int pfd[2];
          pid_t pid;
          unsigned int ret = 0;
          char rep[4096];
          ssize_t n, tot = 0;
          int status;
          const char *kind = "-";
          if (pipe(pfd) != 0) return 2;
          fflush(stdout);
          pid = fork();
          if (pid == 0) {
            int rv;
            close(pfd[0]);
            dup2(pfd[1], 2);
            close(pfd[1]);
            ret = cdio_get_track_sec_count(p, (track_t) u);
            rv = (int) (ret > 100000 ? 100000 : ret);   /* exit code carries nothing; use a pipe-free channel */
            (void) rv;
            fprintf(stderr, "RET %u\n", ret);
            fprintf(stderr, "FNL %u %u %u\n", cdio_get_first_track_num(p), cdio_get_num_tracks(p),
                    cdio_get_last_track_num(p));
            _exit(0);
          }
          close(pfd[1]);
          while ((n = read(pfd[0], rep + tot, sizeof(rep) - 1 - tot)) > 0) {
            tot += n;
            if (tot >= (ssize_t) sizeof(rep) - 1) { /* keep draining */
              char sink[1024];
              while (read(pfd[0], sink, sizeof(sink)) > 0) { }
              break;
            }
          }
          rep[tot] = 0;
          close(pfd[0]);
          waitpid(pid, &status, 0);
          {
            unsigned f = 0, nn = 0, l = 0;
            char *r = strstr(rep, "RET ");
            char *fn = strstr(rep, "FNL ");
            int have_ret = 0;
            if (r) { ret = (unsigned) strtoul(r + 4, NULL, 10); have_ret = 1; }
            if (fn) sscanf(fn + 4, "%u %u %u", &f, &nn, &l);
            if (strstr(rep, "AddressSanitizer")) kind = "asan";
            else if (strstr(rep, "runtime error")) kind = "ubsan";
            else if (!have_ret) kind = "died";
            if (0 != strcmp(kind, "-") && ((!strcmp(kind, "asan") && !shown_asan) ||
                                           (!strcmp(kind, "ubsan") && !shown_ubsan))) {
              if (!strcmp(kind, "asan")) shown_asan = 1; else shown_ubsan = 1;
              fprintf(stderr, "EXAMPLE F=%d N=%d u=%d\n%.1800s\n", g_first, g_num, u, rep);
            }
            {
              /* the indices the careless op was called with outside 0..N, and whether ASan had them poisoned */
              int nbad = 0, npois = 0, minidx = 0, maxidx = 0;
              char *b = rep;
              while ((b = strstr(b, "BADIDX ")) != NULL) {
                int ix, po;
                if (sscanf(b + 7, "%d %d", &ix, &po) == 2) {
                  if (nbad == 0 || ix < minidx) minidx = ix;
                  if (nbad == 0 || ix > maxidx) maxidx = ix;
                  nbad++;
                  npois += po ? 1 : 0;
                }
                b += 7;
              }
              printf("%d %d %d %u %u %u %u %s %d %d %d %d\n", g_first, g_num, u, f, nn, l, have_ret ? ret : 0, kind,
                     nbad, npois, minidx, maxidx);
            }
          }
        }
      }
      free(g_lba);
    }
  return 0;
}
