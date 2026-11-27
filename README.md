# The Tiger in the Rain

PDF 10개, 총 139페이지를 WebP 이미지로 제공하는 정적 리더입니다.

`docs/`가 GitHub Pages 배포 폴더입니다. 구간 선택, 이미지 지연 로딩, 브라우저별 읽던 위치 저장, 확대 및 전체화면을 지원합니다.

원본 PDF는 Git에 포함하지 않습니다. 같은 폴더에 PDF를 두고 `python build.py`를 실행하면 이미지를 생성합니다. Python의 PyMuPDF와 Pillow가 필요합니다.
