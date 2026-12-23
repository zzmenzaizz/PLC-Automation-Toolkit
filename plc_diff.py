"""So sánh từng dòng của hai bản xuất PLC dạng văn bản, chạy ngoại tuyến.
Python 3.8+  |  python plc_diff.py cu.txt moi.txt -o thay_doi.csv
Tệp tiếng Nhật dùng Shift-JIS: thêm --encoding cp932
Chạy thử: python plc_diff.py --demo
Không đọc dự án nhị phân, không kiểm chứng logic hay kết nối PLC.
"""
import argparse
import csv
from difflib import SequenceMatcher
from itertools import zip_longest
from pathlib import Path


def read_lines(path, encoding):
    data = path.read_text(encoding=encoding)
    if any(ord(c) < 32 and c not in "\r\n\t" for c in data):
        raise ValueError("Hãy xuất PLC ra văn bản và kiểm tra bảng mã.")
    return data.splitlines()


def changes(old, new):
    for tag, i, end_i, j, end_j in SequenceMatcher(
            None, old, new, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        # Ghép theo thứ tự trong cùng khối thay đổi.
        for a, b in zip_longest(range(i, end_i), range(j, end_j)):
            kind = "Thêm" if a is None else "Xóa" if b is None else "Sửa"
            yield (kind, a + 1 if a is not None else "",
                   old[a] if a is not None else "",
                   b + 1 if b is not None else "",
                   new[b] if b is not None else "")


def excel_cell(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--encoding", default="utf-8-sig")
    parser.add_argument("-o", type=Path, default=Path("bao_cao.csv"))
    args = parser.parse_args()
    try:
        if args.demo and not args.files:
            old = ["LD M0", "MOV #5 DM0", "END"]
            new = ["LD M0", "MOV #8 DM0", "OUT M1", "END"]
        elif len(args.files) == 2 and not args.demo:
            old, new = [read_lines(p, args.encoding) for p in args.files]
        else:
            parser.error("Chọn --demo hoặc nhập hai tệp theo thứ tự cũ, mới.")
        count = 0
        with args.o.open("x", encoding="utf-8-sig", newline="") as output:
            writer = csv.writer(output, quoting=csv.QUOTE_ALL)
            writer.writerow(["Thay đổi", "Dòng cũ", "Bản cũ", "Dòng mới", "Bản mới"])
            for row in changes(old, new):
                writer.writerow(map(excel_cell, row))
                count += 1
        print(f"{count} dòng thay đổi. Báo cáo: {args.o.resolve()}")
    except FileExistsError:
        parser.error("Báo cáo đã tồn tại. Dùng -o để chọn tên khác.")
    except (OSError, ValueError, LookupError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
