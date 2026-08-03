import re
from dataclasses import dataclass
from typing import Any


TECH_KEYWORDS = {
    "python",
    "fastapi",
    "sqlmodel",
    "sqlalchemy",
    "mysql",
    "chromadb",
    "langchain",
    "react",
    "rag",
    "jwt",
    "pytest",
    "docker",
    "redis",
    "celery",
    "bm25",
}


@dataclass
class JDParserAgent:
    """Extracts structured job requirements from raw JD text."""

    def parse(self, raw_text: str) -> dict[str, Any]:
        lower_text = raw_text.lower()
        skills = sorted({kw for kw in TECH_KEYWORDS if kw in lower_text})
        years = self._extract_years(raw_text)
        return {
            "skills": skills,
            "min_years": years,
            "responsibilities": self._pick_lines(raw_text, ["负责", "设计", "构建", "优化"]),
            "requirements": self._pick_lines(raw_text, ["要求", "熟悉", "掌握", "经验"]),
        }

    def _extract_years(self, text: str) -> int:
        match = re.search(r"(\d+)\s*(?:年|years?)", text, flags=re.IGNORECASE)
        return int(match.group(1)) if match else 0

    def _pick_lines(self, text: str, markers: list[str]) -> list[str]:
        lines = [line.strip(" -•\t") for line in text.splitlines() if line.strip()]
        picked = [line for line in lines if any(marker in line for marker in markers)]
        return picked[:8]


@dataclass
class ResumeAnalyzerAgent:
    """Extracts candidate profile signals from resume text."""

    def extract_profile(self, raw_text: str) -> dict[str, Any]:
        lower_text = raw_text.lower()
        skills = sorted({kw for kw in TECH_KEYWORDS if kw in lower_text})
        years = self._estimate_years(raw_text)
        return {
            "skills": skills,
            "years_of_experience": years,
            "projects": self._pick_lines(raw_text, ["项目", "系统", "平台", "服务"]),
        }

    def _estimate_years(self, text: str) -> float:
        numbers = [int(value) for value in re.findall(r"(\d+)\s*(?:年|years?)", text, re.I)]
        return float(max(numbers)) if numbers else 0.0

    def _pick_lines(self, text: str, markers: list[str]) -> list[str]:
        lines = [line.strip(" -•\t") for line in text.splitlines() if line.strip()]
        picked = [line for line in lines if any(marker in line for marker in markers)]
        return picked[:8]


@dataclass
class MatchAgent:
    """Compares parsed JD requirements with resume signals."""

    def match(self, jd: dict[str, Any], resume: dict[str, Any]) -> dict[str, Any]:
        required = set(jd.get("skills", []))
        owned = set(resume.get("skills", []))
        matched = sorted(required & owned)
        missing = sorted(required - owned)
        skill_score = len(matched) / max(len(required), 1)
        years_score = min(
            float(resume.get("years_of_experience", 0)) / max(jd.get("min_years", 0), 1),
            1.0,
        )
        score = round((skill_score * 0.75 + years_score * 0.25) * 100, 2)
        return {
            "score": score,
            "matched_skills": matched,
            "missing_skills": missing,
            "suggestions": self._suggestions(missing),
        }

    def _suggestions(self, missing: list[str]) -> list[str]:
        if not missing:
            return ["突出量化结果、项目规模、业务价值，并保留与岗位高度匹配的关键词。"]
        return [
            f"补充或强化 {skill} 相关项目经历，最好写出场景、动作和可量化结果。"
            for skill in missing
        ]


@dataclass
class SearchQAAgent:
    """Formats the final answer from retrieved resume/JD contexts."""

    def answer(self, question: str, contexts: list[str]) -> str:
        if not contexts:
            return "知识库中没有检索到足够依据，建议先上传简历或 JD 后再提问。"
        bullet_lines = "\n".join(f"- {text[:220]}" for text in contexts[:5])
        return (
            f"问题：{question}\n\n"
            "基于当前知识库，优先参考以下证据：\n"
            f"{bullet_lines}\n\n"
            "结论：可以围绕命中的技能、岗位要求和项目经历生成更贴合 JD 的简历优化建议。"
        )
