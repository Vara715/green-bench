FROM golang:1.24.3-bookworm
COPY go/ /src/
ARG LEVEL
RUN mkdir -p /bench/bin && cd /src && for b in matrix_mult sorting json_parse hash_bench file_proc; do if [ "$LEVEL" = O0 ]; then go build '-gcflags=-N -l' -o /bench/bin/$b $b.go suite.go; else go build -o /bench/bin/$b $b.go suite.go; fi || exit 1; done
