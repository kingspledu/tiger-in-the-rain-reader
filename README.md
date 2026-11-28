# The Tiger in the Rain

PDF 10개, 총 139페이지를 WebP 이미지로 제공하는 정적 리더입니다.

`docs/`가 GitHub Pages 배포 폴더입니다. 구간 선택, 이미지 지연 로딩, 브라우저별 읽던 위치 저장, 확대 및 전체화면을 지원합니다.

원본 PDF는 Git에 포함하지 않습니다. 같은 폴더에 PDF를 두고 `python build.py`를 실행하면 이미지를 생성합니다. Python의 PyMuPDF와 Pillow가 필요합니다.

`python restore_logos.py`는 OpenCV의 픽셀 보간으로 로고를 제거합니다. 생성형 이미지 모델은 사용하지 않습니다. 글자 마스크와 페이지별 패널 테두리 보정을 사용하며, 그림 위 배지 영역은 일부 질감이 부드러워질 수 있습니다. 작업 전 원본 이미지는 Git에서 제외한 `tmp/original-images/`에 보관합니다. OpenCV와 NumPy가 추가로 필요합니다.

전체화면 버튼은 페이지 상단과 고정 읽기 도구막대에 있습니다. Fullscreen API를 지원하는 브라우저에서는 전체화면으로 진입하고, 지원하지 않을 때는 안내와 함께 소개 영역을 숨기는 읽기 모드를 사용합니다. 읽기 모드는 종료 버튼 또는 Escape로 해제합니다.
