find "$(dirname "${BASH_SOURCE[0]}")/proprietary" -name '*.part00' | while read -r part; do
    out=${part%.part00}
    if [ ! -f "$out" ] || [ -n "$(find "$out".part* -newer "$out")" ]; then
        cat "$out".part* > "$out.tmp" && mv "$out.tmp" "$out"
    fi
done
