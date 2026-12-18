# gvfs !369: the maintainer's second review, 2026-12-10 09:59 UTC

Found on 2026-12-18 in the GitLab notification mail (the records said "waiting for the maintainer" until then;
the notification had not been read). Public text, kept verbatim. Reviewer: Ondrej Holy.

1. On `daemon/gvfsbackendcdda.c`, at `has_pregap`'s `return first_sector >= 0 && cdio_cddap_track_lastsector
   (cdda_backend->drive, 0) >= first_sector;` (note 2962553):

   > The `cdio_cddap_track_firstsector` and `cdio_cddap_track_lastsector` calls are duplicated new in
   > `do_open_for_read`, maybe `has_pregap` can take those values as arguments?

2. On an existing discussion (note 2962554):

   > Not sure it is worth supporting the pregap, but ok, it is hidden on cds, so it can be hidden here as well,
   > however, in that case I would also add support for `query_info` to make it a bit more usable.

3. On `first_track = cdio_get_first_track_num (cdda_backend->drive->p_cdio);` (note 2962555):

   > Can you please report the `cdio_get_track_sec_count` bug upstream?

4. A new discussion (note 2962556):

   > It would be also nice to make the leak fixes as separate commit.

State on 2026-12-18: unanswered. To do, each needing the owner's word for anything posted: (1) pass the two
sector values into `has_pregap`; (2) `query_info` for the pregap track; (3) a report to libcdio for the
`cdio_get_track_sec_count` defect (registered here as X5); (4) the leak fixes as their own commit; then a new
revision and replies.
