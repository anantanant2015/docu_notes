FROM alpine:3.20 AS build

RUN apk add --no-cache build-base git cmake bash curl

WORKDIR /build
RUN git clone https://github.com/ggerganov/llama.cpp
WORKDIR /build/llama.cpp
RUN make -j4 LLAMA_SERVER=1

FROM alpine:3.20

RUN apk add --no-cache libstdc++ bash curl

COPY --from=build /build/llama.cpp/llama-server /usr/local/bin/llama-server
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

VOLUME ["/models"]
EXPOSE 8080

ENTRYPOINT ["/entrypoint.sh"]
