# -*- coding: utf-8 -*-

import logging
import plistlib
import shutil
import sqlite3
from multiprocessing import Pool
from pathlib import Path

from bs4 import BeautifulSoup

# 配置参数
docset_folder = Path("./loguru.docset")
num_worker = 8

# 设置日志
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def normalize_path(path_str):
    """标准化路径为统一的 POSIX 格式"""
    if path_str.startswith("http"):
        return path_str

    # 统一使用正斜杠
    path_str = path_str.replace("\\", "/")

    # 移除开头的 ./
    path_str = path_str.lstrip("./")

    return path_str


def get_api_methods():
    """从 api.html 中提取所有 API 方法"""
    try:
        soup = BeautifulSoup(
            Path("./loguru.readthedocs.io/en/latest/api.html").open(encoding="utf-8"),
            "lxml",
        )
        items = []

        # 查找包含方法链接的列表项
        method_links = soup.find_all("a", class_="reference internal")

        for link in method_links:
            # 检查链接文本是否以 () 结尾，表示是方法
            text = link.get_text(strip=True)
            href = link.get("href", "")

            if text.endswith("()") and href and not href.startswith("http"):
                # 提取方法名（去掉括号）
                method_name = text[:-2]
                path = normalize_path(href)

                # 确定方法类型
                if method_name.lower() == "logger":
                    doc_type = "Class"
                else:
                    doc_type = "Method"

                items.append((method_name, doc_type, path))

        return items
    except Exception as e:
        logging.error(f"Error in get_api_methods: {e}")
        return []


def get_logger_class_details():
    """从 logger.html 中提取 Logger 类的详细信息"""
    try:
        soup = BeautifulSoup(
            Path("./loguru.readthedocs.io/en/latest/api/logger.html").open(
                encoding="utf-8"
            ),
            "lxml",
        )
        items = []

        # 查找所有的 section（每个方法通常在一个 section 中）
        sections = soup.find_all("section", id=True)

        for section in sections:
            section_id = section.get("id", "")
            # 查找方法标题
            method_heading = section.find("dt", id=True)

            if method_heading:
                method_text = method_heading.get_text(strip=True)
                # 检查是否是方法（包含括号）
                if "(" in method_text and ")" in method_text:
                    # 提取方法名
                    method_name = method_text.split("(")[0].strip()

                    # 跳过 Logger 类本身
                    if method_name.lower() != "logger":
                        path = f"api/logger.html#{section_id}"
                        items.append((method_name, "Method", path))

        return items
    except Exception as e:
        logging.error(f"Error in get_logger_class_details: {e}")
        return []


def get_overview_items():
    """获取概述部分的条目"""
    try:
        soup = BeautifulSoup(
            Path("./loguru.readthedocs.io/en/latest/overview.html").open(
                encoding="utf-8"
            ),
            "lxml",
        )
        items = []

        # 获取一级标题
        i = soup.find_all("li", class_="toctree-l1")
        for x in i:
            link = x.find("a", class_="reference internal")
            if link:
                href = link.get("href", "")
                if href and not href.startswith("http"):
                    path = normalize_path(href)
                    items.append((link.get_text(strip=True), "Guide", path))

        return items
    except Exception as e:
        logging.error(f"Error in get_overview_items: {e}")
        return []


def get_resources_items():
    """获取帮助和指南部分的条目"""
    try:
        soup = BeautifulSoup(
            Path("./loguru.readthedocs.io/en/latest/resources.html").open(
                encoding="utf-8"
            ),
            "lxml",
        )
        items = []

        # 获取一级标题
        i = soup.find_all("li", class_="toctree-l1")
        for x in i:
            link = x.find("a", class_="reference internal")
            if link:
                href = link.get("href", "")
                if href and not href.startswith("http"):
                    path = normalize_path(href)
                    items.append((link.get_text(strip=True), "Guide", path))

        return items
    except Exception as e:
        logging.error(f"Error in get_resources_items: {e}")
        return []


def get_resources_subitems():
    """获取资源和指南子条目"""
    items = []

    # migration guide
    try:
        soup = BeautifulSoup(
            Path("./loguru.readthedocs.io/en/latest/resources/migration.html").open(
                encoding="utf-8"
            ),
            "lxml",
        )

        # 获取所有章节
        sections = soup.find_all("section", id=True)
        for section in sections:
            section_id = section.get("id")
            section_title = (
                section.find("h1") or section.find("h2") or section.find("h3")
            )
            if section_title:
                title_text = section_title.get_text(strip=True)
                if title_text and not title_text.startswith("_"):
                    path = f"resources/migration.html#{section_id}"
                    items.append((title_text, "Guide", path))

    except Exception as e:
        logging.error(f"Error in get_resources_subitems (migration): {e}")

    # troubleshooting
    try:
        soup = BeautifulSoup(
            Path(
                "./loguru.readthedocs.io/en/latest/resources/troubleshooting.html"
            ).open(encoding="utf-8"),
            "lxml",
        )

        # 获取所有章节
        sections = soup.find_all("section", id=True)
        for section in sections:
            section_id = section.get("id")
            section_title = (
                section.find("h1") or section.find("h2") or section.find("h3")
            )
            if section_title:
                title_text = section_title.get_text(strip=True)
                if title_text and not title_text.startswith("_"):
                    path = f"resources/troubleshooting.html#{section_id}"
                    items.append((title_text, "Guide", path))

    except Exception as e:
        logging.error(f"Error in get_resources_subitems (troubleshooting): {e}")

    # recipes
    try:
        soup = BeautifulSoup(
            Path("./loguru.readthedocs.io/en/latest/resources/recipes.html").open(
                encoding="utf-8"
            ),
            "lxml",
        )

        # 获取所有章节
        sections = soup.find_all("section", id=True)
        for section in sections:
            section_id = section.get("id")
            section_title = (
                section.find("h1") or section.find("h2") or section.find("h3")
            )
            if section_title:
                title_text = section_title.get_text(strip=True)
                if title_text and not title_text.startswith("_"):
                    path = f"resources/recipes.html#{section_id}"
                    items.append((title_text, "Recipe", path))

    except Exception as e:
        logging.error(f"Error in get_resources_subitems (recipes): {e}")

    return items


def get_project_items():
    """获取项目信息部分的条目"""
    try:
        soup = BeautifulSoup(
            Path("./loguru.readthedocs.io/en/latest/project.html").open(
                encoding="utf-8"
            ),
            "lxml",
        )
        items = []

        # 获取一级标题
        i = soup.find_all("li", class_="toctree-l1")
        for x in i:
            link = x.find("a", class_="reference internal")
            if link:
                href = link.get("href", "")
                if href and not href.startswith("http"):
                    path = normalize_path(href)
                    items.append((link.get_text(strip=True), "Project", path))

        return items
    except Exception as e:
        logging.error(f"Error in get_project_items: {e}")
        return []


def get_project_subitems():
    """获取项目信息子条目"""
    items = []

    # contributing
    try:
        soup = BeautifulSoup(
            Path("./loguru.readthedocs.io/en/latest/project/contributing.html").open(
                encoding="utf-8"
            ),
            "lxml",
        )

        # 获取所有章节
        sections = soup.find_all("section", id=True)
        for section in sections:
            section_id = section.get("id")
            section_title = (
                section.find("h1") or section.find("h2") or section.find("h3")
            )
            if section_title:
                title_text = section_title.get_text(strip=True)
                if title_text and not title_text.startswith("_"):
                    path = f"project/contributing.html#{section_id}"
                    items.append((title_text, "Project", path))

    except Exception as e:
        logging.error(f"Error in get_project_subitems (contributing): {e}")

    # license
    try:
        soup = BeautifulSoup(
            Path("./loguru.readthedocs.io/en/latest/project/license.html").open(
                encoding="utf-8"
            ),
            "lxml",
        )

        # 获取所有章节
        sections = soup.find_all("section", id=True)
        for section in sections:
            section_id = section.get("id")
            section_title = (
                section.find("h1") or section.find("h2") or section.find("h3")
            )
            if section_title:
                title_text = section_title.get_text(strip=True)
                if title_text and not title_text.startswith("_"):
                    path = f"project/license.html#{section_id}"
                    items.append((title_text, "Project", path))

    except Exception as e:
        logging.error(f"Error in get_project_subitems (license): {e}")

    # changelog
    try:
        soup = BeautifulSoup(
            Path("./loguru.readthedocs.io/en/latest/project/changelog.html").open(
                encoding="utf-8"
            ),
            "lxml",
        )

        # 获取所有章节
        sections = soup.find_all("section", id=True)
        for section in sections:
            section_id = section.get("id")
            section_title = (
                section.find("h1") or section.find("h2") or section.find("h3")
            )
            if section_title:
                title_text = section_title.get_text(strip=True)
                if title_text and not title_text.startswith("_"):
                    path = f"project/changelog.html#{section_id}"
                    items.append((title_text, "Project", path))

    except Exception as e:
        logging.error(f"Error in get_project_subitems (changelog): {e}")

    return items


def get_main_index():
    """获取主页面的主要条目"""
    try:
        soup = BeautifulSoup(
            Path("./loguru.readthedocs.io/en/latest/index.html").open(encoding="utf-8"),
            "lxml",
        )
        items = []

        # 获取主要导航条目
        i = soup.find_all("li", class_="toctree-l1")
        for x in i:
            link = x.find("a", class_="reference internal")
            if link:
                href = link.get("href", "")
                if href and not href.startswith("http"):
                    path = normalize_path(href)
                    text = link.get_text(strip=True)
                    # 根据文本内容确定类型
                    if "API" in text:
                        doc_type = "Module"
                    elif "Overview" in text:
                        doc_type = "Guide"
                    elif "Resources" in text or "Help" in text:
                        doc_type = "Guide"
                    elif "Project" in text:
                        doc_type = "Project"
                    else:
                        doc_type = "Guide"

                    items.append((text, doc_type, path))

        return items
    except Exception as e:
        logging.error(f"Error in get_main_index: {e}")
        return []


# deduplicate
def deduplicate(items: list, name: str):
    """去重"""
    set_items = set(items)
    print(
        "The number of {} is {}, and the number is {} after removing duplicated items.".format(
            name, len(items), len(set_items)
        )
    )
    return list(set_items)


def generate_docset():
    """生成文档集结构"""
    if docset_folder.exists():
        shutil.rmtree(docset_folder)

    # 复制文档文件
    print("Copying documents...")
    shutil.copytree(
        Path("./loguru.readthedocs.io/en/latest"),
        docset_folder / "Contents/Resources/Documents",
    )

    # 创建 Info.plist
    info_plist = dict(
        CFBundleIdentifier="loguru",
        CFBundleName="Loguru",
        DocSetPlatformFamily="loguru",
        isDashDocset=True,
        dashIndexFilePath="index.html",
        isJavaScriptEnabled=True,
    )
    with (docset_folder / "Contents/Info.plist").open("wb") as f:
        plistlib.dump(info_plist, f)

    print("Docset structure generated.")


def write_to_sqlite(doc_set: list):
    """写入 SQLite 索引"""
    print("Writing to sqlite.... It may take seconds... Please wait...")

    # 确保目录存在
    (docset_folder / "Contents/Resources").mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(docset_folder / "Contents/Resources/docSet.dsidx"))
    cur = conn.cursor()

    try:
        cur.execute("DROP TABLE searchIndex;")
    except sqlite3.OperationalError:
        pass

    cur.execute(
        "CREATE TABLE searchIndex (id INTEGER PRIMARY KEY, name TEXT, type TEXT, path TEXT);"
    )
    cur.execute("CREATE UNIQUE INDEX anchor ON searchIndex (name, type, path);")

    # 写入数据前再次标准化路径
    normalized_docs = []
    for name, type_, path in doc_set:
        normalized_path = normalize_path(path)
        normalized_docs.append((name, type_, normalized_path))

    for item in normalized_docs:
        cur.execute(
            "INSERT OR IGNORE INTO searchIndex (name, type, path) VALUES (?,?,?)",
            item,
        )
        print(f"Added: {item[0]} ({item[1]}) -> {item[2]}")

    conn.commit()
    conn.close()
    print(f"SQLite index created with {len(normalized_docs)} entries.")


def check_docset_structure():
    """检查生成的文档集结构"""
    print("\nChecking docset structure...")

    required_files = [
        "Contents/Info.plist",
        "Contents/Resources/docSet.dsidx",
        "Contents/Resources/Documents/index.html",
    ]

    for file_path in required_files:
        full_path = docset_folder / file_path
        if full_path.exists():
            print(f"✓ {file_path}")
        else:
            print(f"✗ {file_path} - MISSING")


if __name__ == "__main__":
    print("Starting Loguru docset generation...")

    # 收集文档条目
    print("Collecting main index items...")
    main_index = list(get_main_index())

    print("Collecting API methods from api.html...")
    api_methods = list(get_api_methods())

    print("Collecting detailed Logger class methods...")
    logger_methods = list(get_logger_class_details())

    print("Collecting overview items...")
    overview_items = list(get_overview_items())

    print("Collecting resources items...")
    resources_items = list(get_resources_items())
    resources_subitems = list(get_resources_subitems())

    print("Collecting project items...")
    project_items = list(get_project_items())
    project_subitems = list(get_project_subitems())

    # 合并所有文档条目
    docs = []
    docs.extend(main_index)
    docs.extend(api_methods)
    docs.extend(logger_methods)
    docs.extend(overview_items)
    docs.extend(resources_items)
    docs.extend(resources_subitems)
    docs.extend(project_items)
    docs.extend(project_subitems)

    print(f"Total entries collected: {len(docs)}")

    # 去重
    docs = deduplicate(docs, "all documents")

    # 生成文档集
    print("Generating docset...")
    generate_docset()

    # 写入索引
    write_to_sqlite(docs)

    # 检查最终结构
    check_docset_structure()

    print("\n✅ Done! Loguru docset generated successfully.")
    print(f"📁 Docset location: {docset_folder.absolute()}")
    print("🚀 You can now copy this folder to your Zeal docsets directory.")
