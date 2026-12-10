#!/usr/bin/env bash
# Environment setup for libRadtran
export LIBRADTRAN_HOME="/home/sandeep/Music/pp/libRadtran-2.0.6/install"
export PATH="$LIBRADTRAN_HOME/bin:$PATH"
export LIBRADTRAN_DATA_FILES="$LIBRADTRAN_HOME/share/libRadtran/data"

echo "libRadtran environment loaded:"
echo "  uvspec path: $(which uvspec)"
echo "  data files:  $LIBRADTRAN_DATA_FILES"

# Environment setup for ARTDECO
export ARTDECO_HOME="/home/sandeep/Music/pp/ARTDECO_V1.2.0"
export PATH="$ARTDECO_HOME/src:$PATH"

echo "ARTDECO environment loaded:"
echo "  artdeco path: $ARTDECO_HOME/src/artdeco"

