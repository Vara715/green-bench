FROM golang:1.22
COPY go/ /src/
RUN mkdir -p /bench/bin && cd /src && for f in *.go; do b=$(basename $f .go); \
    go build -o /bench/bin/${b}_def $f && go build -trimpath -ldflags "-s -w" -o /bench/bin/${b}_opt $f; done
