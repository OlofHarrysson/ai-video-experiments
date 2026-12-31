# the chosen takes: sh pick.sh name take [name take ...]
cd "$(dirname "$0")"; mkdir -p output-designs output-shapes; n=""
while [ $# -gt 0 ]; do cp output-takes/$1-$2.png output-designs/$1.png; n="$n $1"; shift 2; done
uv run --script ../../../../tools/prep.py output-designs output-shapes $n
