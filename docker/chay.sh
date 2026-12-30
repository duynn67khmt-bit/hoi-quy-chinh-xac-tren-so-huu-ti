#!/bin/sh
# Việc ảnh Docker làm được: bao-cao (mặc định), test, giao-dien, hoặc chạy thẳng một lệnh khác.
set -eu

man_hinh_ao() {
  # Lần trước tắt ngang thì hai file này còn lại trong container, và màn hình ảo tưởng số 1 đang có người dùng.
  rm -f /tmp/.X1-lock /tmp/.X11-unix/X1
  # Màn hình ảo số 1, chỉ nghe bên trong container.
  Xtigervnc :1 -geometry 1280x800 -depth 24 -localhost=1 -SecurityTypes None -AlwaysShared=1 >/tmp/man_hinh.log 2>&1 &
  export DISPLAY=:1
  for lan in 1 2 3 4 5 6 7 8 9 10; do [ -S /tmp/.X11-unix/X1 ] && return; sleep 0.5; done
  cat /tmp/man_hinh.log; exit 1
}

case "$1" in
  bao-cao)
    exec python -m hoi_quy_chinh_xac.main ;;
  test)
    shift
    man_hinh_ao
    exec python -m pytest "$@" ;;
  giao-dien)
    man_hinh_ao
    matchbox-window-manager -use_titlebar no &
    websockify --web /usr/share/novnc 6080 localhost:5901 >/tmp/web.log 2>&1 &
    echo "Mở http://127.0.0.1:6080 trên trình duyệt. Gõ thoat trong cửa sổ hoặc bấm Ctrl+C ở đây để dừng."
    exec python -m hoi_quy_chinh_xac.giao_dien ;;
  *)
    exec "$@" ;;
esac
