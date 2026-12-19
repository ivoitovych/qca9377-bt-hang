/* probe.c — open an image through the real drivers and ask cdio_get_track_sec_count() for every track number 0..255.
 * Usage: probe IMAGE
 * Output: "OPEN ok|fail", "FNL first num last", then one line "u ret sanitizer" per u (sanitizer: - | asan | ubsan | died).
 * Each u runs in a forked child so that a sanitizer abort is attributed to its u. */
#ifdef HAVE_CONFIG_H
#include "config.h"
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/wait.h>
#include <cdio/cdio.h>
#include <cdio/logging.h>

static void log_quiet(cdio_log_level_t l, const char *m) { }

int main(int argc, char **argv)
{
  const char *path = argv[1];
  size_t len = strlen(path);
  CdIo_t *p;
  int u, shown = 0;

  if (!getenv("PROBE_LOG")) cdio_log_set_handler(log_quiet); else cdio_loglevel_default = CDIO_LOG_DEBUG;
  setvbuf(stdout, NULL, _IOLBF, 0);
  if (len > 4 && 0 == strcmp(path + len - 4, ".toc")) p = cdio_open_cdrdao(path);
  else if (len > 4 && 0 == strcmp(path + len - 4, ".nrg")) p = cdio_open_nrg(path);
  else p = cdio_open_bincue(path);
  if (!p) { printf("OPEN fail\n"); return 0; }
  printf("OPEN ok\n");
  printf("FNL %u %u %u\n", cdio_get_first_track_num(p), cdio_get_num_tracks(p), cdio_get_last_track_num(p));
  for (u = 0; u < 256; u++) {
    int pfd[2];
    pid_t pid;
    char rep[8192];
    ssize_t n, tot = 0;
    int status;
    unsigned ret = 0;
    const char *kind = "-";
    if (pipe(pfd) != 0) return 2;
    fflush(stdout);
    pid = fork();
    if (pid == 0) {
      close(pfd[0]);
      dup2(pfd[1], 2);
      close(pfd[1]);
      ret = cdio_get_track_sec_count(p, (track_t) u);
      fprintf(stderr, "RET %u\n", ret);
      _exit(0);
    }
    close(pfd[1]);
    while ((n = read(pfd[0], rep + tot, sizeof(rep) - 1 - tot)) > 0) {
      tot += n;
      if (tot >= (ssize_t) sizeof(rep) - 1) {
        char sink[1024];
        while (read(pfd[0], sink, sizeof(sink)) > 0) { }
        break;
      }
    }
    rep[tot] = 0;
    close(pfd[0]);
    waitpid(pid, &status, 0);
    {
      char *r = strstr(rep, "RET ");
      if (r) ret = (unsigned) strtoul(r + 4, NULL, 10);
      if (strstr(rep, "AddressSanitizer")) kind = "asan";
      else if (strstr(rep, "runtime error")) kind = "ubsan";
      else if (!r) kind = "died";
      if (strcmp(kind, "-") && !shown) { shown = 1; fprintf(stderr, "EXAMPLE u=%d\n%.2500s\n", u, rep); }
    }
    printf("%d %u %s\n", u, ret, kind);
  }
  return 0;
}
