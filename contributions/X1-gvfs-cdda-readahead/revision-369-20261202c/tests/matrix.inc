# matrix.inc — sourced by in-container-r2-*.sh. Needs: LIB (libcdio source dir), /out, /t (tests),
# and a function src_of TARGET SOURCE that prints the backend file; SOURCES is the list of
# source names. Appends one line per run to /out/results.tsv and the full output to /out/run.log.
TRACK=/t/v4/gvfs-cdda-track-test.py
LISTING=/t/v4/gvfs-cdda-listing-test.py

run_cases() {   # $1 target, $2 test label, $3 program; case lines "label args" on stdin
  while read -r label args; do
    [ -z "$label" ] && continue
    for s in $SOURCES; do
      res=$(timeout 60 python3 -I "$3" "$(src_of $1 $s)" "$LIB" $args 2>&1)
      rc=$?
      echo "=== $2 $1 $label $s exit $rc"
      echo "$res"
      printf "%s\t%s\t%s\t%s\t%s\t%s\n" "$2" "$1" "$label" "$s" "$rc" "$(echo "$res" | grep -v '^  ' | tail -1)" >> /out/results.tsv
    done
  done
}

run_matrix() {   # $1 target
run_cases $1 open $TRACK <<CASES
tracks-1-3_open-1 1 1
tracks-1-3_open-3 1 3
tracks-1-3_open-0 1 0
tracks-1-3_open-4 1 4
tracks-1-3_open-99 1 99
tracks-1-3_open-257 1 257
tracks-1-3_data-3_open-3 1 3 --data 3
tracks-1-3_data-3_open-2 1 2 --data 3
tracks-2-4_open-4 2 4
tracks-2-4_open-2 2 2
tracks-2-4_open-1 2 1
tracks-2-4_open-5 2 5
tracks-5-7_open-5 5 5
tracks-5-7_open-7 5 7
tracks-5-7_open-4 5 4
tracks-5-7_open-8 5 8
tracks-97-99_open-99 97 99
tracks-2-4_data-2_open-2 2 2 --data 2
CASES
run_cases $1 open-invalid-disc $TRACK <<CASES
first-sentinel_open-1 255 1 --invalid-disc
last-sentinel_open-1 1 1 --count-reported 255 --invalid-disc
both-sentinel_open-1 255 1 --count-reported 255 --invalid-disc
first-0_open-1 0 1 --invalid-disc
first-0_open-2 0 2 --invalid-disc
last-100_open-99 98 99 --invalid-disc
first-gt-last_open-5 5 5 --count-reported 0 --invalid-disc
CASES
run_cases $1 open-sectors $TRACK <<CASES
neg-first-sector 1 2 --toc 1=-10
neg-last-sector 1 2 --toc 1=0 --toc 2=0
neg-both-sectors 1 2 --toc 1=-20 --toc 2=-10
last-before-first 1 2 --toc 1=2000 --toc 2=1000
first-equals-last 1 2 --toc 1=100 --toc 2=101
CASES
run_cases $1 listing $LISTING <<CASES
tracks-1-3 1
tracks-2-4 2
tracks-5-7 5
tracks-1-3_data-3 1 --data 3
tracks-2-4_data-2 2 --data 2
first-sentinel 255 --invalid-disc
last-sentinel 1 --count-reported 255 --invalid-disc
both-sentinel 255 --count-reported 255 --invalid-disc
first-0 0 --invalid-disc
last-100 98 --invalid-disc
first-gt-last 5 --count-reported 0 --invalid-disc
CASES
run_cases $1 listing-real-metadata $LISTING <<CASES
tracks-1-3_varlen 1 --varlen --real-metadata
tracks-2-4_varlen 2 --varlen --real-metadata
tracks-5-7_varlen 5 --varlen --real-metadata
tracks-1-3_data-3_varlen 1 --data 3 --varlen --real-metadata
CASES
run_cases $1 open-track0 $TRACK <<CASES
pregap-750_Track-0 1 0 --pregap 750
pregap-750_Track-00 1 0 --pregap 750 --number-text 00
pregap-750_Track-000 1 0 --pregap 750 --number-text 000
pregap-1_Track-0 1 0 --pregap 1
pregap-750_first-2_Track-0 2 0 --pregap 750
no-pregap_Track-0 1 0
no-pregap_Track-00 1 0 --number-text 00
pregap-750_Track-1 1 1 --pregap 750
pregap-750_Track-3 1 3 --pregap 750
pregap-750_Track-4 1 4 --pregap 750
pregap-750_Track-100 1 0 --pregap 750 --number-text 100
pregap-750_Track-+0 1 0 --pregap 750 --number-text +0
pregap-750_Track-0x 1 0 --pregap 750 --number-text 0x
CASES
run_cases $1 open-track0-invalid-disc $TRACK <<CASES
pregap-750_first-sentinel 255 0 --pregap 750 --invalid-disc
pregap-750_last-sentinel 1 0 --pregap 750 --count-reported 255 --invalid-disc
pregap-750_both-sentinel 255 0 --pregap 750 --count-reported 255 --invalid-disc
pregap-750_first-0 0 0 --pregap 750 --invalid-disc
pregap-750_last-100 98 0 --pregap 750 --invalid-disc
pregap-750_first-gt-last 5 0 --pregap 750 --count-reported 0 --invalid-disc
CASES
run_cases $1 open-track0-sectors $TRACK <<CASES
track1-starts-at--10 1 0 --toc 0=-10
track1-starts-at-0 1 0 --toc 0=0
track1-starts-at-1 1 0 --toc 0=1
CASES
run_cases $1 listing-pregap $LISTING <<CASES
pregap-750_tracks-1-3 1 --pregap 750
pregap-750_tracks-2-4 2 --pregap 750
pregap-750_tracks-1-3_varlen_real-metadata 1 --pregap 750 --varlen --real-metadata
CASES
}
