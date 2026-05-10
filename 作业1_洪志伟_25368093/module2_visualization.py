import csv
from collections import Counter
import math
from pathlib import Path
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


INPUT_FILE_NAME = "cleaned_data.csv"
MULTI_CHOICE_BINARY_FILE_NAME = "multi_choice_binary.csv"
Q6_RANKED_FILE_NAME = "q6_ranked.csv"
SUMMARY_FILE_NAME = "descriptive_summary.csv"
OUTPUT_DIR_NAME = "output"

SINGLE_CHOICE_QUESTIONS = {
    "q1": "1、 您的年级:",
    "q2": "2、您是否有企业实习或实践项目经历?",
    "q4": "4、您是否了解2025年1月1日实施的《中华人民共和国学位法》关于“硕士专业学位研究生可以通过‘规定的实践成果’代替传统学位论文来申请学位”的政策？",
    "q5": "5、 您是否清楚本校MIB对实践成果的具体要求和标准?",
}

MULTI_CHOICE_QUESTIONS = {
    "q3": "3、您在实习/实践中是否产出过以下材料?（请根据实际产出选择，可多选，最多3项）",
    "q7": "7、 您选择上述类型的主要原因是:(最多选3项)",
    "q8": "8、 您认为以下哪些实践成果不适合作为学位论文的替代形式?(多选，最多选3个)",
    "q11": "11、您目前最担心的问题是:(最多选3项)",
    "q12": "12、您希望学院在制定\"实践成果分类标准\"时,应重点考虑哪些因素?(最多选3项)",
    "q13": "13、您希望学院提供哪些支持工具?(多选，最多选3个)",
}

Q6_COLUMN = '6、 如果学院允许以 "实践成果 "替代传统学位论文 ,您最愿意选择以下哪种形式?(请选择最多3项并排序 ,1=最愿意，2=次选。3=第三选)'


def configure_chinese_font() -> None:
    plt.rcParams["font.sans-serif"] = [
        "Arial Unicode MS",
        "PingFang SC",
        "Heiti SC",
        "Songti SC",
        "SimHei",
        "Microsoft YaHei",
        "DejaVu Sans",
    ]
    plt.rcParams["axes.unicode_minus"] = False


def wrap_label(label: str, width: int = 14) -> str:
    return "\n".join(textwrap.wrap(label, width=width, break_long_words=False))


def read_cleaned_data(file_path: Path) -> list[dict[str, str]]:
    with file_path.open("r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def read_csv_rows(file_path: Path) -> list[dict[str, str]]:
    with file_path.open("r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def write_csv_rows(file_path: Path, headers: list[str], rows: list[dict[str, object]]) -> None:
    with file_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def is_binary_value(value: str) -> bool:
    return value.strip() in {"0", "1", "0.0", "1.0", ""}


def binary_to_int(value: str) -> int:
    text = value.strip()
    if text == "":
        return 0
    return int(float(text))


def split_multi_choice(value: str) -> list[str]:
    text = value.strip()
    if not text or text == "(空)":
        return []
    return [item.strip() for item in text.split("┋") if item.strip()]


def split_ranked_choice(value: str) -> list[str]:
    text = value.strip()
    if not text or text == "(空)":
        return []
    return [item.strip() for item in text.split("→") if item.strip()][:3]


def likert_value(value: str, column_name: str) -> int:
    text = value.strip()
    if not text:
        raise ValueError(f"{column_name} 存在空白李克特分值。")

    score = int(float(text))
    if score < 1 or score > 5:
        raise ValueError(f"{column_name} 存在超出 1-5 范围的分值: {value}")
    return score


def numeric_value(value: str, column_name: str) -> float:
    text = value.strip()
    if not text:
        raise ValueError(f"{column_name} 存在空白数值。")
    return float(text)


def frequency_table(rows: list[dict[str, str]], column_name: str) -> list[tuple[str, int, float]]:
    values = [row[column_name].strip() or "未填答" for row in rows]
    total_count = len(values)
    counts = Counter(values)
    return [
        (option, count, count / total_count * 100)
        for option, count in counts.most_common()
    ]


def plot_single_choice(question_code: str, column_name: str, rows: list[dict[str, str]], output_dir: Path) -> None:
    table = frequency_table(rows, column_name)
    options = [item[0] for item in table]
    counts = [item[1] for item in table]
    percentages = [item[2] for item in table]

    figure, axes = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw={"width_ratios": [1.2, 1]})
    figure.suptitle(f"{question_code.upper()} 单选题频率分布", fontsize=16, fontweight="bold")

    bar_axis = axes[0]
    wrapped_options = [wrap_label(option) for option in options]
    bars = bar_axis.barh(wrapped_options, counts, color="#4C78A8")
    bar_axis.invert_yaxis()
    bar_axis.set_xlabel("频数")
    bar_axis.set_title("条形图")

    max_count = max(counts) if counts else 0
    bar_axis.set_xlim(0, max_count * 1.25 if max_count else 1)
    for bar, count, percentage in zip(bars, counts, percentages):
        bar_axis.text(
            bar.get_width() + max_count * 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"{count}人 ({percentage:.1f}%)",
            va="center",
            fontsize=10,
        )

    pie_axis = axes[1]
    pie_labels = [f"{option}: {count}人" for option, count in zip(options, counts)]
    wedges, _, _ = pie_axis.pie(
        counts,
        autopct="%1.1f%%",
        startangle=90,
        pctdistance=0.72,
        textprops={"fontsize": 9},
    )
    pie_axis.set_title("饼图")
    pie_axis.legend(wedges, pie_labels, loc="lower center", bbox_to_anchor=(0.5, -0.18), fontsize=9)

    figure.tight_layout(rect=[0, 0.04, 1, 0.94])
    output_path = output_dir / f"desc_{question_code}.png"
    figure.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(figure)
    print(f"{output_path} 已保存")


def question_binary_columns(rows: list[dict[str, str]], question_code: str) -> list[str]:
    if not rows:
        raise ValueError(f"output/multi_choice_binary.csv 没有数据行，无法计算 {question_code.upper()} 选择率。")

    columns = list(rows[0].keys())
    prefix = f"{question_code.upper()}_"
    binary_columns = [
        column
        for column in columns
        if column.startswith(prefix)
        if all(is_binary_value(row.get(column, "")) for row in rows)
    ]

    if not binary_columns:
        raise ValueError(
            f"output/multi_choice_binary.csv 中未找到 {question_code.upper()} 的 0/1 宽表列。"
            f"请先生成类似 {prefix}选项名 的二值列后再运行本图表步骤。"
        )

    return binary_columns


def build_multi_choice_binary(rows: list[dict[str, str]], output_path: Path) -> None:
    question_options = {
        question_code: sorted({option for row in rows for option in split_multi_choice(row[column_name])})
        for question_code, column_name in MULTI_CHOICE_QUESTIONS.items()
    }
    headers = [
        f"{question_code.upper()}_{option}"
        for question_code, options in question_options.items()
        for option in options
    ]
    binary_rows = []

    for row in rows:
        binary_row = {}
        for question_code, column_name in MULTI_CHOICE_QUESTIONS.items():
            selected_options = set(split_multi_choice(row[column_name]))
            for option in question_options[question_code]:
                binary_row[f"{question_code.upper()}_{option}"] = int(option in selected_options)
        binary_rows.append(binary_row)

    write_csv_rows(output_path, headers, binary_rows)
    print(f"{output_path} 已生成，包含 Q3、Q7、Q8、Q11、Q12、Q13 的 0/1 宽表列")


def plot_multi_choice(question_code: str, binary_rows: list[dict[str, str]], output_dir: Path) -> None:
    binary_columns = question_binary_columns(binary_rows, question_code)
    total_count = len(binary_rows)
    table = []

    prefix = f"{question_code.upper()}_"
    for column in binary_columns:
        selected_count = sum(binary_to_int(row.get(column, "")) for row in binary_rows)
        selection_rate = selected_count / total_count * 100
        option_name = column.removeprefix(prefix)
        table.append((option_name, selected_count, selection_rate))

    table.sort(key=lambda item: item[2], reverse=True)
    options = [item[0] for item in table]
    counts = [item[1] for item in table]
    rates = [item[2] for item in table]

    figure, axis = plt.subplots(figsize=(11, max(5, len(options) * 0.65)))
    bars = axis.barh([wrap_label(option, width=20) for option in options], rates, color="#59A14F")
    axis.invert_yaxis()
    axis.set_title(f"{question_code.upper()} 多选题选择率", fontsize=16, fontweight="bold")
    axis.set_xlabel("选择率（%）")
    axis.set_xlim(0, max(rates) * 1.2 if rates else 100)

    max_rate = max(rates) if rates else 0
    for bar, count, rate in zip(bars, counts, rates):
        axis.text(
            bar.get_width() + max_rate * 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"{count}人 ({rate:.1f}%)",
            va="center",
            fontsize=10,
        )

    figure.tight_layout()
    output_path = output_dir / f"desc_{question_code}.png"
    figure.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(figure)
    print(f"{output_path} 已保存")


def q9_columns(rows: list[dict[str, str]]) -> list[str]:
    if not rows:
        raise ValueError("cleaned_data.csv 没有数据行，无法计算 Q9 李克特量表。")

    columns = [column for column in rows[0].keys() if column.startswith("9、")]
    if len(columns) != 10:
        raise ValueError(f"Q9 应包含 10 个维度列，当前识别到 {len(columns)} 个。")
    return columns


def q9_dimension_label(column_name: str) -> str:
    if "—" in column_name:
        text = column_name.split("—", 1)[1]
    else:
        text = column_name.removeprefix("9、")

    return text.split(":", 1)[0].strip()


def plot_q9_likert(rows: list[dict[str, str]], output_dir: Path) -> None:
    columns = q9_columns(rows)
    labels = [q9_dimension_label(column) for column in columns]
    values_by_dimension = [
        [likert_value(row[column], column) for row in rows]
        for column in columns
    ]
    means = [sum(values) / len(values) for values in values_by_dimension]
    score_distributions = [Counter(values) for values in values_by_dimension]

    figure = plt.figure(figsize=(16, 7))
    figure.suptitle("Q9 李克特量表：维度均值与分布", fontsize=16, fontweight="bold")

    radar_axis = figure.add_subplot(1, 2, 1, projection="polar")
    angles = [2 * math.pi * index / len(labels) for index in range(len(labels))]
    closed_angles = angles + angles[:1]
    closed_means = means + means[:1]

    radar_axis.plot(closed_angles, closed_means, color="#E15759", linewidth=2)
    radar_axis.fill(closed_angles, closed_means, color="#E15759", alpha=0.22)
    radar_axis.set_title("10个维度均值雷达图", pad=18)
    radar_axis.set_theta_offset(math.pi / 2)
    radar_axis.set_theta_direction(-1)
    radar_axis.set_thetagrids([angle * 180 / math.pi for angle in angles], [wrap_label(label, 8) for label in labels], fontsize=9)
    radar_axis.set_ylim(1, 5)
    radar_axis.set_yticks([1, 2, 3, 4, 5])
    radar_axis.set_yticklabels(["1", "2", "3", "4", "5"], fontsize=8)

    for angle, mean_value in zip(angles, means):
        radar_axis.text(angle, min(mean_value + 0.25, 5), f"{mean_value:.2f}", ha="center", va="center", fontsize=8)

    box_axis = figure.add_subplot(1, 2, 2)
    boxplot = box_axis.boxplot(values_by_dimension, tick_labels=[wrap_label(label, 8) for label in labels], patch_artist=True, showmeans=True)
    for box in boxplot["boxes"]:
        box.set_facecolor("#76B7B2")
        box.set_alpha(0.65)

    box_axis.set_title("10个维度分布箱线图")
    box_axis.set_ylabel("评分（1-5分）")
    box_axis.set_ylim(0.5, 5.5)
    box_axis.set_yticks([1, 2, 3, 4, 5])
    box_axis.tick_params(axis="x", labelrotation=35, labelsize=9)
    box_axis.grid(axis="y", alpha=0.25)

    for index, distribution in enumerate(score_distributions, start=1):
        total_count = sum(distribution.values())
        mode_score, mode_count = distribution.most_common(1)[0]
        box_axis.text(index, 0.7, f"众数{mode_score}\n{mode_count}/{total_count}", ha="center", va="bottom", fontsize=7)

    figure.tight_layout(rect=[0, 0.04, 1, 0.93])
    output_path = output_dir / "desc_q9.png"
    figure.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(figure)
    print(f"{output_path} 已保存")


def q10_columns(rows: list[dict[str, str]]) -> list[str]:
    if not rows:
        raise ValueError("cleaned_data.csv 没有数据行，无法计算 Q10 权重分配题。")

    columns = [column for column in rows[0].keys() if column.startswith("10、")]
    if len(columns) != 5:
        raise ValueError(f"Q10 应包含 5 个评价主体列，当前识别到 {len(columns)} 个。")
    return columns


def q10_subject_label(column_name: str) -> str:
    if "—" in column_name:
        return column_name.split("—", 1)[1].strip()
    return column_name.removeprefix("10、").strip()


def plot_q10_weight_allocation(rows: list[dict[str, str]], output_dir: Path) -> None:
    columns = q10_columns(rows)
    labels = [q10_subject_label(column) for column in columns]
    values_by_subject = [
        [numeric_value(row[column], column) for row in rows]
        for column in columns
    ]
    mean_weights = [sum(values) / len(values) for values in values_by_subject]
    mean_total = sum(mean_weights)

    sample_totals = [
        sum(numeric_value(row[column], column) for column in columns)
        for row in rows
    ]
    abnormal_total_count = sum(abs(total - 100) > 0.01 for total in sample_totals)

    figure, axis = plt.subplots(figsize=(13, 4.8))
    colors = ["#4E79A7", "#F28E2B", "#59A14F", "#E15759", "#B07AA1"]
    left = 0.0

    for label, mean_weight, color in zip(labels, mean_weights, colors):
        axis.barh(["平均权重"], [mean_weight], left=left, color=color, label=label)
        if mean_weight >= 5:
            axis.text(
                left + mean_weight / 2,
                0,
                f"{mean_weight:.1f}%",
                ha="center",
                va="center",
                color="white",
                fontsize=10,
                fontweight="bold",
            )
        else:
            axis.text(left + mean_weight + 0.4, 0, f"{mean_weight:.1f}%", ha="left", va="center", fontsize=9)
        left += mean_weight

    axis.set_title("Q10 评价主体平均权重分配", fontsize=16, fontweight="bold")
    axis.set_xlabel("平均权重（%）")
    axis.set_xlim(0, max(100, mean_total) * 1.08)
    axis.set_yticks([0])
    axis.grid(axis="x", alpha=0.25)
    axis.legend(loc="lower center", bbox_to_anchor=(0.5, -0.42), ncol=3, fontsize=9)
    axis.text(
        0,
        -0.55,
        f"均值权重合计: {mean_total:.1f}%    样本权重合计不等于100%的记录数: {abnormal_total_count}",
        ha="left",
        va="center",
        fontsize=10,
    )

    figure.tight_layout(rect=[0, 0.12, 1, 1])
    output_path = output_dir / "desc_q10.png"
    figure.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(figure)
    print(f"{output_path} 已保存")


def build_q6_ranked_rows(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    ranked_rows = []

    for row in rows:
        choices = split_ranked_choice(row[Q6_COLUMN])
        ranked_rows.append(
            {
                "Q6原始值": row[Q6_COLUMN],
                "第1选": choices[0] if len(choices) >= 1 else "",
                "第2选": choices[1] if len(choices) >= 2 else "",
                "第3选": choices[2] if len(choices) >= 3 else "",
            }
        )

    return ranked_rows


def plot_q6_ranked_choice(rows: list[dict[str, str]], output_dir: Path) -> None:
    ranked_rows = build_q6_ranked_rows(rows)
    ranked_path = output_dir / Q6_RANKED_FILE_NAME
    write_csv_rows(ranked_path, ["Q6原始值", "第1选", "第2选", "第3选"], ranked_rows)
    print(f"{ranked_path} 已生成，包含 Q6 第1选、第2选、第3选")

    score_counter = Counter()
    weight_by_rank = {"第1选": 3, "第2选": 2, "第3选": 1}
    for ranked_row in ranked_rows:
        for rank_name, weight in weight_by_rank.items():
            option = str(ranked_row[rank_name]).strip()
            if option:
                score_counter[option] += weight

    score_table = score_counter.most_common()
    options = [item[0] for item in score_table]
    scores = [item[1] for item in score_table]

    figure, axis = plt.subplots(figsize=(14, 6.5))
    bars = axis.bar(range(len(options)), scores, color="#EDC948")
    axis.set_title("Q6 排序题加权得分", fontsize=16, fontweight="bold")
    axis.set_ylabel("加权总分（第1选×3，第2选×2，第3选×1）")
    axis.set_xticks(range(len(options)))
    axis.set_xticklabels([wrap_label(option, 12) for option in options], rotation=30, ha="right", fontsize=9)
    axis.grid(axis="y", alpha=0.25)
    axis.set_ylim(0, max(scores) * 1.15 if scores else 1)

    for bar, score in zip(bars, scores):
        axis.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(scores) * 0.02,
            str(score),
            ha="center",
            va="bottom",
            fontsize=10,
        )

    figure.tight_layout()
    output_path = output_dir / "desc_q6.png"
    figure.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(figure)
    print(f"{output_path} 已保存")


def add_summary_row(
    summary_rows: list[dict[str, object]],
    question_code: str,
    question_type: str,
    metric: str,
    item: str,
    value: object = "",
    count: object = "",
    percentage: object = "",
    sample_size: object = "",
    note: str = "",
) -> None:
    summary_rows.append(
        {
            "题号": question_code.upper(),
            "题型": question_type,
            "指标": metric,
            "项目": item,
            "数值": value,
            "人数": count,
            "百分比": percentage,
            "样本数": sample_size,
            "备注": note,
        }
    )


def q6_score_table(rows: list[dict[str, str]]) -> list[tuple[str, int]]:
    score_counter = Counter()
    weight_by_index = {0: 3, 1: 2, 2: 1}

    for row in rows:
        for index, option in enumerate(split_ranked_choice(row[Q6_COLUMN])):
            score_counter[option] += weight_by_index[index]

    return score_counter.most_common()


def write_descriptive_summary(rows: list[dict[str, str]], binary_rows: list[dict[str, str]], output_dir: Path) -> None:
    summary_rows: list[dict[str, object]] = []
    sample_size = len(rows)

    for question_code, column_name in SINGLE_CHOICE_QUESTIONS.items():
        for option, count, percentage in frequency_table(rows, column_name):
            add_summary_row(
                summary_rows,
                question_code,
                "单选题",
                "频率分布",
                option,
                count,
                count,
                f"{percentage:.2f}%",
                sample_size,
            )

    for question_code in MULTI_CHOICE_QUESTIONS:
        prefix = f"{question_code.upper()}_"
        for column in question_binary_columns(binary_rows, question_code):
            selected_count = sum(binary_to_int(row.get(column, "")) for row in binary_rows)
            selection_rate = selected_count / len(binary_rows) * 100
            add_summary_row(
                summary_rows,
                question_code,
                "多选题",
                "选择率",
                column.removeprefix(prefix),
                f"{selection_rate:.2f}%",
                selected_count,
                f"{selection_rate:.2f}%",
                len(binary_rows),
            )

    for option, score in q6_score_table(rows):
        add_summary_row(
            summary_rows,
            "q6",
            "排序题",
            "加权总分",
            option,
            score,
            "",
            "",
            sample_size,
            "第1选×3，第2选×2，第3选×1",
        )

    for column in q9_columns(rows):
        label = q9_dimension_label(column)
        values = [likert_value(row[column], column) for row in rows]
        mean_value = sum(values) / len(values)
        add_summary_row(
            summary_rows,
            "q9",
            "李克特量表",
            "均值",
            label,
            f"{mean_value:.3f}",
            "",
            "",
            sample_size,
            "1-5分",
        )

        distribution = Counter(values)
        for score in range(1, 6):
            count = distribution.get(score, 0)
            percentage = count / sample_size * 100
            add_summary_row(
                summary_rows,
                "q9",
                "李克特量表",
                f"{score}分分布",
                label,
                score,
                count,
                f"{percentage:.2f}%",
                sample_size,
            )

    q10_subject_columns = q10_columns(rows)
    sample_totals = [
        sum(numeric_value(row[column], column) for column in q10_subject_columns)
        for row in rows
    ]
    abnormal_total_count = sum(abs(total - 100) > 0.01 for total in sample_totals)

    for column in q10_subject_columns:
        label = q10_subject_label(column)
        values = [numeric_value(row[column], column) for row in rows]
        mean_weight = sum(values) / len(values)
        add_summary_row(
            summary_rows,
            "q10",
            "权重分配题",
            "平均权重",
            label,
            f"{mean_weight:.3f}%",
            "",
            f"{mean_weight:.2f}%",
            sample_size,
        )

    add_summary_row(
        summary_rows,
        "q10",
        "权重分配题",
        "样本权重合计校验",
        "合计不等于100%的记录数",
        abnormal_total_count,
        abnormal_total_count,
        f"{abnormal_total_count / sample_size * 100:.2f}%",
        sample_size,
    )

    summary_path = output_dir / SUMMARY_FILE_NAME
    headers = ["题号", "题型", "指标", "项目", "数值", "人数", "百分比", "样本数", "备注"]
    write_csv_rows(summary_path, headers, summary_rows)
    print(f"{summary_path} 已保存，包含 {len(summary_rows)} 行描述性统计汇总")


def main() -> None:
    configure_chinese_font()

    project_dir = Path(__file__).resolve().parent
    output_dir = project_dir / OUTPUT_DIR_NAME
    input_path = output_dir / INPUT_FILE_NAME
    multi_choice_binary_path = output_dir / MULTI_CHOICE_BINARY_FILE_NAME

    rows = read_cleaned_data(input_path)
    print(f"读取有效样本数: {len(rows)}")

    for question_code, column_name in SINGLE_CHOICE_QUESTIONS.items():
        plot_single_choice(question_code, column_name, rows, output_dir)

    build_multi_choice_binary(rows, multi_choice_binary_path)
    binary_rows = read_csv_rows(multi_choice_binary_path)
    for question_code in MULTI_CHOICE_QUESTIONS:
        plot_multi_choice(question_code, binary_rows, output_dir)

    plot_q9_likert(rows, output_dir)
    plot_q10_weight_allocation(rows, output_dir)
    plot_q6_ranked_choice(rows, output_dir)
    write_descriptive_summary(rows, binary_rows, output_dir)


if __name__ == "__main__":
    main()


"""
如何在终端执行：
1. 进入当前目录：cd /Users/zzzzwhahong/Desktop/未命名文件夹
2. 如未安装依赖，先执行：/Users/zzzzwhahong/Desktop/未命名文件夹/.venv/bin/python -m pip install matplotlib
3. 运行脚本：/Users/zzzzwhahong/Desktop/未命名文件夹/.venv/bin/python module2_visualization.py

预期看到什么：
1. 终端先打印读取到的有效样本数
2. 依次打印 4 个单选题图表文件的“已保存”提示
3. output/desc_q1.png、output/desc_q2.png、output/desc_q4.png、output/desc_q5.png 被生成或覆盖
4. output/multi_choice_binary.csv 被生成或覆盖，内容为 Q3、Q7、Q8、Q11、Q12、Q13 的 0/1 宽表
5. output/desc_q3.png、output/desc_q7.png、output/desc_q8.png、output/desc_q11.png、output/desc_q12.png、output/desc_q13.png 被生成或覆盖，图中按选择率从高到低展示各题选项
6. output/desc_q9.png 被生成或覆盖，左侧为10个维度均值雷达图，右侧为10个维度分布箱线图
7. output/desc_q10.png 被生成或覆盖，展示5个评价主体的平均权重堆积条形图
8. output/q6_ranked.csv 被生成或覆盖，内容为 Q6 原始值与第1选、第2选、第3选
9. output/desc_q6.png 被生成或覆盖，展示 Q6 各选项加权总分柱状图
10. output/descriptive_summary.csv 被生成或覆盖，汇总各题关键统计量
11. Q1、Q2、Q4、Q5 每张图左侧为频数条形图，右侧为百分比饼图
"""