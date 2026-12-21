/* freebsd-mock.c — runs libcdio's REAL FreeBSD driver code (lib/driver/FreeBSD/freebsd.c) against a chosen table of contents.
 * There is no CD device: the program opens /dev/null as the "device" and defines ioctl() itself, so the driver's
 * CDIOREADTOCHEADER and CDIOREADTOCENTRY calls are answered from the command line. Everything above the ioctl is libcdio's code.
 * Usage: freebsd-mock FIRST LAST LEADOUT_LSN LSN_OF_TRACK_FIRST ... (one LSN per track given; missing ones are 0)
 * Output: what cdio_get_first_track_num / num_tracks / last_track_num say, then every u in 0..255 where
 * cdio_get_track_sec_count(u) is not 0 (and every u when ALL=1 in the environment). */
#define ioctl mock_ioctl
#include <sys/types.h>
#include <sys/ioctl.h>
#include <sys/cdio.h>
#include <arpa/inet.h>
#include <errno.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <cdio/cdio.h>

static int g_first, g_last, g_lead;
static int g_lsn[300];

int ioctl(int fd, unsigned long req, ...)
{
  va_list ap;
  void *arg;
  va_start(ap, req);
  arg = va_arg(ap, void *);
  va_end(ap);
  if (req == CDIOREADTOCHEADER) {
    struct ioc_toc_header *h = arg;
    h->len = 0;
    h->starting_track = g_first;
    h->ending_track = g_last;
    return 0;
  }
  if (req == CDIOREADTOCENTRY) {
    struct ioc_read_toc_single_entry *e = arg;
    int t = e->track;
    int lsn = 0;
    if (t == 0xAA) lsn = g_lead;
    else if (t >= g_first && t - g_first < 300) lsn = g_lsn[t - g_first];
    e->entry.control = 0;
    e->entry.addr.lba = htonl((uint32_t) lsn);
    return 0;
  }
  /* every other ioctl (CDIOCALLOW and the like) succeeds */
  return 0;
}

int main(int argc, char **argv)
{
  CdIo_t *p;
  int u, i;

  if (argc < 4) return 2;
  g_first = atoi(argv[1]);
  g_last = atoi(argv[2]);
  g_lead = (int) strtol(argv[3], NULL, 10);
  for (i = 4; i < argc && i - 4 < 300; i++) g_lsn[i - 4] = (int) strtol(argv[i], NULL, 10);
  p = cdio_open_am_freebsd("/dev/null", "ioctl");
  if (!p) { printf("open failed\n"); return 1; }
  printf("first %u num %u last %u\n", cdio_get_first_track_num(p), cdio_get_num_tracks(p), cdio_get_last_track_num(p));
  fflush(stdout);
  for (u = 0; u < 256; u++) {
    unsigned n = cdio_get_track_sec_count(p, (track_t) u);
    if (n || getenv("ALL")) printf("sec_count(%d) = %u\n", u, n);
  }
  return 0;
}
