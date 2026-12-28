# Ảnh có sẵn Python, Pytest, Z3, tkinter và màn hình ảo. Cách dùng: mục Docker trong README.md.
FROM python:3.14-slim-trixie@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0

# libtk8.6 cho tkinter, z3 cho M8, tini để đóng container cho gọn.
# Bốn gói sau đưa cửa sổ lên trình duyệt: màn hình ảo, trang web, cầu nối và khung cửa sổ.
RUN apt-get -o Acquire::Retries=3 update \
 && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
      libtk8.6 z3 tini fonts-dejavu-core \
      tigervnc-standalone-server novnc websockify matchbox-window-manager \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -m 1777 /tmp/.X11-unix \
 && useradd --create-home nhom

WORKDIR /du_an
COPY . .
RUN pip install --no-cache-dir -e ".[test]" \
 && chown -R nhom /du_an \
 && cp docker/index.html /usr/share/novnc/

USER nhom
EXPOSE 6080
ENTRYPOINT ["tini", "--", "sh", "/du_an/docker/chay.sh"]
CMD ["bao-cao"]
