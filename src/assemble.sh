#!/bin/bash
set -e
cd /mnt/projects/dev/clinic-dataviz
CH=out/media/videos/charts/1080p60
FM=out/media/videos/film/1080p60
ORDER=("$FM/OpenerCard.mp4" "$FM/TitleCard.mp4" "$CH/PainPareto.mp4" "$CH/PriorityMatrix.mp4" "$FM/PlatformArchitecture.mp4" \
       "$FM/Cap1.mp4" "$FM/Cap2.mp4" "$FM/Cap3.mp4" "$FM/Cap4.mp4" "$FM/Cap5.mp4" "$FM/Cap6.mp4" "$FM/Cap7.mp4" \
       "$FM/EconomicsScene.mp4" "$FM/CloseCard.mp4")
: > out/concat_list.txt
for f in "${ORDER[@]}"; do
  [ -f "$f" ] || { echo "MISSING $f"; exit 1; }
  echo "file '$(realpath "$f")'" >> out/concat_list.txt
done
mkdir -p out/film
ffmpeg -y -f concat -safe 0 -i out/concat_list.txt -c:v libx264 -pix_fmt yuv420p -r 60 -crf 18 \
  -movflags +faststart out/film/clinic_problem_film.mp4 -loglevel error
echo "ASSEMBLED:"; ffmpeg -i out/film/clinic_problem_film.mp4 2>&1 | grep Duration
