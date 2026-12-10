#!/bin/bash
# Mayo LDCT-and-Projection-data image series (TCIA, CC BY 4.0) listed in mayo/series_list.txt.
# Run from the repository root. Resumable: finished zips are skipped.
mkdir -p data/mayo_raw
tr -d '\r' < mayo/series_list.txt | while read pid kind uid; do
  z="data/mayo_raw/${pid}_${kind}.zip"
  [ -f "$z" ] && { echo "$z exists - skip"; continue; }
  for t in 1 2 3 4; do
    curl -sf -m 3600 -o "$z.part" "https://services.cancerimagingarchive.net/nbia-api/services/v1/getImage?SeriesInstanceUID=$uid" && mv "$z.part" "$z" && break
    echo "retry $t for $z"; sleep $((t*20))
  done
  echo "$(date +%H:%M) $z $(du -h "$z" 2>/dev/null | cut -f1)"
done
echo "MAYO DOWNLOAD DONE"
