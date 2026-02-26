FROM alpine:3.20 AS build

RUN apk add --no-cache build-base git cmake bash curl linux-headers

WORKDIR /build
RUN git clone https://github.com/ggerganov/llama.cpp
WORKDIR /build/llama.cpp
RUN cmake -S . -B build -DLLAMA_BUILD_SERVER=ON -DCMAKE_BUILD_TYPE=Release
RUN cmake --build build --target llama-server -j4

FROM alpine:3.20

RUN apk add --no-cache libstdc++ libgcc libgomp bash curl

COPY --from=build /build/llama.cpp/build/bin/llama-server /usr/local/bin/llama-server
COPY --from=build /build/llama.cpp/build/bin/*.so* /usr/local/lib/
ENV LD_LIBRARY_PATH=/usr/local/lib
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

VOLUME ["/models"]
EXPOSE 8080

ENTRYPOINT ["/entrypoint.sh"]
