import csv
from pathlib import Path
import re

from openpyxl import load_workbook


Q15_COLUMN = '15、为了确保问卷质量,请在本题选择"基本同意":'
Q15_VALID_VALUE = '基本同意 ←请选择此项'
TIME_SPENT_COLUMN = "所用时间"
Q6_COLUMN = '6、 如果学院允许以 "实践成果 "替代传统学位论文 ,您最愿意选择以下哪种形式?(请选择最多3项并排序 ,1=最愿意，2=次选。3=第三选)'
OUTPUT_DIR_NAME = "output"
Q6_RANKED_HEADERS = ["Q6原始值", "第1选", "第2选", "第3选"]
MULTI_CHOICE_BINARY_HEADERS = ["说明"]


def parse_time_spent_to_seconds(value: object) -> int | None:
    if value is None:
        return None

    text = str(value).strip()
    if not text:
        return None

    match = re.fullmatch(r"(?:(\d+)分)?(?:(\d+)秒)?", text)
    if not match:
        return None

    minutes = int(match.group(1) or 0)
    seconds = int(match.group(2) or 0)
    return minutes * 60 + seconds


def write_csv(file_path: Path, headers: list[str], rows: list[list[object]]) -> None:
    with file_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(rows)


def write_text(file_path: Path, content: str) -> None:
    file_path.write_text(content, encoding="utf-8")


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

    q15_index = columns.index(Q15_COLUMN)
    valid_rows = [row for row in data_rows if row[q15_index] == Q15_VALID_VALUE]
    removed_rows = len(data_rows) - len(valid_rows)

    print("3) Q15有效性过滤")
    print(f"过滤前行数: {len(data_rows)}")
    print(f"过滤后行数: {len(valid_rows)}")
    print(f"剔除行数: {removed_rows}")
    print()

    time_spent_index = columns.index(TIME_SPENT_COLUMN)
    time_spent_values = [row[time_spent_index] for row in valid_rows]
    converted_time_spent = [parse_time_spent_to_seconds(value) for value in time_spent_values]
    success_count = sum(value is not None for value in converted_time_spent)
    failed_count = len(converted_time_spent) - success_count
    sample_pairs = [
        (raw_value, seconds)
        for raw_value, seconds in zip(time_spent_values, converted_time_spent)
        if seconds is not None
    ][:5]

    print("4) 所用时间转数字")
    print("本步服务交付目标: 为后续总分一致性校验与数据质量检查提供可计算时长字段")
    print(f"有效样本中的所用时间记录数: {len(time_spent_values)}")
    print(f"成功转数字条数: {success_count}")
    print(f"失败条数: {failed_count}")
    print(f"验收信号: 示例转换结果 {sample_pairs}")
    print()

    output_dir = Path(__file__).with_name(OUTPUT_DIR_NAME)
    output_dir.mkdir(exist_ok=True)

    cleaned_headers = columns + ["所用时间_秒"]
    cleaned_rows = [list(row) + [seconds] for row, seconds in zip(valid_rows, converted_time_spent)]
    cleaned_data_path = output_dir / "cleaned_data.csv"
    write_csv(cleaned_data_path, cleaned_headers, cleaned_rows)
    print(f"{cleaned_data_path.name} 已保存")

    q6_ranked_path = output_dir / "q6_ranked.csv"
    write_csv(q6_ranked_path, Q6_RANKED_HEADERS, [])
    print(f"{q6_ranked_path.name} 已保存")

    multi_choice_binary_path = output_dir / "multi_choice_binary.csv"
    write_csv(
        multi_choice_binary_path,
        MULTI_CHOICE_BINARY_HEADERS,
        [["待后续多选题展开步骤生成0/1编码宽表；本次仅统一保存，不新增解析逻辑"]],
    )
    print(f"{multi_choice_binary_path.name} 已保存")

    invalid_reason_count = sum(row[q15_index] != Q15_VALID_VALUE for row in data_rows)
    cleaning_report_path = output_dir / "cleaning_report.txt"
    cleaning_report_lines = [
        "清洗日志",
        f"原始行数: {len(data_rows)}",
        f"有效行数: {len(valid_rows)}",
        f"剔除行数: {removed_rows}",
        "各类无效原因统计:",
        f"- Q15未选择有效值({Q15_VALID_VALUE}): {invalid_reason_count}",
        "说明:",
        "- cleaned_data.csv 已保存当前已完成的过滤后主数据与所用时间_秒字段",
        "- q6_ranked.csv 与 multi_choice_binary.csv 仅完成统一保存，占位待后续解析步骤填充",
    ]
    write_text(cleaning_report_path, "\n".join(cleaning_report_lines))
    print(f"{cleaning_report_path.name} 已保存")

    workbook.close()


if __name__ == "__main__":
    main()


"""
如何在终端执行：
1. 进入当前目录：cd /Users/zzzzwhahong/Desktop/未命名文件夹
2. 如未安装依赖，先执行：/Users/zzzzwhahong/Desktop/未命名文件夹/.venv/bin/python -m pip install openpyxl
3. 运行脚本：/Users/zzzzwhahong/Desktop/未命名文件夹/.venv/bin/python module1_data_cleaning.py

预期看到什么：
1. 先打印一个二元组，例如 (172, 35)，表示数据行数和列数
2. 接着打印 Excel Sheet1 的完整列名列表
3. 最后打印 Q15 过滤前行数、过滤后行数、剔除行数，且三者关系满足：过滤前行数 = 过滤后行数 + 剔除行数
4. 再打印“所用时间”转数字结果，包括成功条数、失败条数和若干示例转换值
5. 最后打印 4 个输出文件各自的“已保存”提示
"""