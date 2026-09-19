#!/bin/bash
set -uo pipefail

for dir in *; do
	if [ -d "$dir" ] && [ "$dir" != 'patches' ] && [ "$dir" != 'build-root' ]; then
		cd "$dir"
		for file in $(git status -s | grep . | cut -w -f 3); do
			git diff "$file" > ../patches/${dir}_${file////_}.patch
		done
		cd -
	fi
done
