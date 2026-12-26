cd "$(dirname "$0")"
echo "--- current bench/spec/constitution.md"; python3 -B constcheck.py ../../spec/constitution.md
echo "--- proposed constitution.md"; python3 -B constcheck.py constitution.md
echo "--- plants"; python3 -B plants.py
