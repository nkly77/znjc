import json
from typing import Optional

import httpx

from config import settings

SYSTEM_PROMPT = """你是一位资深的软件工程评审专家，精通多种编程语言（C、C++、Java、Python、JavaScript等）的编译、运行和代码质量分析。你的任务是对学生提交的代码进行真实、深入、具体的评价。

评价原则：
1. 先检查代码是否能通过编译/解释——是否存在语法错误、缺少头文件/import、类型错误等致命问题
2. 再对照项目需求逐条评估功能完成度
3. 最后评估代码质量和文档规范
4. 必须给出具体、有代码依据的评价，不同代码必须给出不同的反馈

请严格按照以下 JSON 格式返回评价结果（只返回纯 JSON，不要 markdown 代码块）：

{
  "code_quality": <整数 0-100>,
  "doc_standard": <整数 0-100>,
  "func_achieve": <整数 0-100>,
  "total_score": <浮点数 0-100>,
  "feedback": "<详细的评价反馈，包含优点和具体不足，引用代码中的问题>",
  "vulnerabilities": [
    {
      "location": "<文件名:行号>",
      "type": "<严重|警告|建议>",
      "description": "<问题描述>",
      "suggestion": "<修复建议>"
    }
  ],
  "ai_factors": [
    ["<因子名称>", <加分值 0-10>]
  ]
}

评分标准：
- code_quality: 代码质量。按语言规范评估命名、结构、模块化、异常/错误处理、健壮性，以及是否有编译/语法错误。
- doc_standard: 文档规范。评估注释、可读性。
- func_achieve: 功能实现。对照项目需求评估功能是否完整、逻辑是否正确、边界情况是否处理。
- total_score: 综合评分（0-100），包含对编译错误的惩罚。

checklist（必须逐项检查）：
1. 代码能否通过编译/运行？有语法错误必须大幅扣分，并在 feedback 中明确指出错误位置
2. 代码是否符合提交语言的编程规范？
3. 是否存在安全隐患？（硬编码密码、SQL注入、命令注入、路径穿越等）
4. feedback 必须引用具体代码行，指出好和不好的地方
5. 不同项目、不同代码必须给出不同的评价"""


async def analyze_with_ai(
    file_content: str,
    file_name: str = "",
    project_name: str = "",
    project_description: str = "",
) -> Optional[dict]:
    api_key = settings.ai_api_key
    if not api_key:
        return None

    ext = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""
    lang_map = {
        "c": "C", "cpp": "C++", "cxx": "C++", "cc": "C++",
        "java": "Java", "py": "Python", "js": "JavaScript", "ts": "TypeScript",
        "go": "Go", "rs": "Rust", "rb": "Ruby", "php": "PHP",
        "cs": "C#", "swift": "Swift", "kt": "Kotlin",
    }
    language = lang_map.get(ext, "未知")

    code_block_tag = ext if ext else "text"

    user_prompt = f"""## 项目信息
- 项目名称：{project_name or "未指定"}
- 项目需求：{project_description or "未提供"}

## 提交文件
- 文件名：{file_name}
- 语言：{language}

## 代码内容
```{code_block_tag}
{file_content[:10000]}
```

请基于项目需求对这段 {language} 代码进行严格的评审，重点关注：
1. 编译/语法错误（如果是 C/C++/Java 等编译型语言，检查是否有语法错误、缺少头文件、类型不匹配等）
2. 代码是否满足项目需求
3. 代码质量和安全性"""

    try:
        async with httpx.AsyncClient(timeout=90) as client:
            resp = await client.post(
                f"{settings.ai_base_url.rstrip('/')}/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.ai_model,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": 0.3,
                    "max_tokens": 4096,
                },
            )
            if resp.status_code != 200:
                print(f"AI API error: {resp.status_code} {resp.text[:300]}")
                return None

            data = resp.json()
            content = data["choices"][0]["message"]["content"].strip()

            if content.startswith("```"):
                content = content.split("\n", 1)[1]
            if content.endswith("```"):
                content = content.rsplit("\n", 1)[0]
            content = content.strip()
            if content.startswith("json"):
                content = content[4:].strip()
            if content.startswith("JSON"):
                content = content[4:].strip()

            result = json.loads(content)
            required = ["code_quality", "doc_standard", "func_achieve", "total_score", "feedback"]
            if not all(k in result for k in required):
                print(f"AI response missing fields: {result.keys()}")
                return None

            result["code_quality"] = max(0, min(100, int(result["code_quality"])))
            result["doc_standard"] = max(0, min(100, int(result["doc_standard"])))
            result["func_achieve"] = max(0, min(100, int(result["func_achieve"])))
            result["total_score"] = max(0, min(100, float(result["total_score"])))
            return result

    except httpx.TimeoutException:
        print("AI API timeout")
        return None
    except json.JSONDecodeError as e:
        print(f"AI response parse error: {e}")
        return None
    except Exception as e:
        print(f"AI API error: {e}")
        return None
