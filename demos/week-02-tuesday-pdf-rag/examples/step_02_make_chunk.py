import pdfplumber

from read_pdf import PDF

page_number = 1
row_number = 2  # 표 제목 행은 0번, 종이팩 행은 2번입니다.
with pdfplumber.open(PDF) as pdf:
    row = pdf.pages[page_number - 1].extract_table()[row_number]

# 품목과 배출요령 칸을 한 행에서 읽고, 줄바꿈을 공백으로 바꿔 한 덩어리로 묶습니다.
source_text = " ".join(" ".join(cell.split()) for cell in row if cell)
chunk_id = f"{page_number}:{row_number}"
chunk = {"text": f"품목별 배출 | {source_text}", "pages": [page_number]}

print(f"청크 {chunk_id} · PDF {chunk['pages'][0]}쪽")  # 답변에 붙일 쪽 번호를 함께 보관합니다.
print(chunk["text"])
