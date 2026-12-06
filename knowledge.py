from pathlib import Path
import re

# 知识库根目录
KNOWLEDGE_DIR = Path("knowledge_base")


def load_knowledge():
    """
    读取知识库中的所有 Markdown 文件
    """
    documents = []

    for file_path in KNOWLEDGE_DIR.rglob("*.md"):
        try:
            content = file_path.read_text(encoding="utf-8")

            documents.append({
                "title": file_path.stem,
                "content": content,
                "source": str(file_path)
            })

        except Exception as e:
            print(f"读取文件失败：{file_path}，原因：{e}")

    return documents


def split_text(text, chunk_size=500):
    """
    将长文本切分成较小的文本块
    """
    paragraphs = re.split(r"\n\s*\n", text)

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:
        paragraph = paragraph.strip()

        if not paragraph:
            continue

        if len(current_chunk) + len(paragraph) > chunk_size:
            if current_chunk:
                chunks.append(current_chunk)

            current_chunk = paragraph

        else:
            current_chunk += "\n" + paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def retrieve_knowledge(question, top_k=3):
    """
    根据关键词匹配检索相关知识
    """

    documents = load_knowledge()

    results = []

    # 提取问题中的关键词
    keywords = set(re.findall(r"[\u4e00-\u9fff]{2}|[a-zA-Z0-9]+", question))

    for document in documents:

        chunks = split_text(document["content"])

        for chunk in chunks:

            score = sum(
                1 for keyword in keywords
                if keyword in chunk
            )

            if score > 0:

                results.append({
                    "content": chunk,
                    "source": document["source"],
                    "score": score
                })

    # 按照匹配分数排序
    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return results[:top_k]