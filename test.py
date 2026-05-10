from pathlib import Path

from openpyxl import load_workbook


def main() -> None:
	excel_path = Path(__file__).with_name("学生问卷172份.xlsx")
	workbook = load_workbook(excel_path, read_only=True, data_only=True)
	worksheet = workbook["Sheet1"]

	rows = list(worksheet.iter_rows(values_only=True))
	columns = list(rows[0]) if rows else []
	data_rows = rows[1:] if len(rows) > 1 else []

	print("1) 数据行列数")
	print((len(data_rows), len(columns)))
	print()

	print("2) 列名清单")
	print(columns)
	print()

	print("3) 前5行预览")
	preview_rows = data_rows[:5]
	for index, row in enumerate(preview_rows, start=1):
		row_dict = {column: value for column, value in zip(columns, row)}
		print(f"第{index}行: {row_dict}")
	print()

	print("4) 每列的数据类型")
	for column_index, column_name in enumerate(columns):
		observed_types = []
		for row in data_rows:
			value = row[column_index] if column_index < len(row) else None
			if value is None:
				continue
			type_name = type(value).__name__
			if type_name not in observed_types:
				observed_types.append(type_name)

		if not observed_types:
			observed_types = ["NoneType"]

		print(f"{column_name}: {', '.join(observed_types)}")

	workbook.close()


if __name__ == "__main__":
	main()


"""
如何在终端执行：
1. 进入当前目录：cd /Users/zzzzwhahong/Desktop/未命名文件夹
2. 如未安装依赖，先执行：/Users/zzzzwhahong/Desktop/未命名文件夹/.venv/bin/python -m pip install openpyxl
3. 运行脚本：/Users/zzzzwhahong/Desktop/未命名文件夹/.venv/bin/python test.py

预期看到什么：
1. 先打印一个二元组，例如 (172, N)，表示数据行数和列数
2. 接着打印列名列表
3. 然后按行打印 Sheet1 的前 5 行预览，每行显示为列名到单元格值的映射
4. 最后打印每一列观察到的原始 Python 类型，例如 str、int、float、datetime、NoneType 等
"""
