import pdfplumber

from models import embed
from read_pdf import PDF

with pdfplumber.open(PDF) as pdf:
    # PDF 1쪽의 표에서 종이팩 행을 고릅니다. 파이썬은 0부터 셉니다.
    row = pdf.pages[0].extract_table()[2]

# 빈 칸을 빼고 품목과 배출 요령을 한 덩어리로 묶습니다.
chunk = " ".join(cell for cell in row if cell)
# E5에서 문서 입력 앞에는 passage:를 붙입니다.
vector = embed([f"passage: {chunk}"])[0]

print("PDF 1쪽 · 종이팩 청크")
print(chunk)
print(f"벡터 · {len(vector) // 4}개 숫자")  # float32 숫자 하나는 4바이트입니다.
