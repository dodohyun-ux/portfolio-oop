"""포트폴리오 페이지 생성기.

    python build.py                                   # data/projects.json -> docs/
    python build.py --data examples/invalid-projects.json   # 잘못된 데이터 확인용
"""
import argparse
import sys
from pathlib import Path

from portfolio.builder import PageBuilder, PortfolioDataError, load_portfolio
from portfolio.renderers import HtmlCardRenderer, MarkdownTableRenderer

ROOT = Path(__file__).parent


def build_all(data_path: Path, out_dir: Path) -> int:
    portfolio = load_portfolio(data_path)   # 잘못된 데이터면 여기서 예외가 나고 멈춘다

    site_template = (ROOT / "templates" / "index.html").read_text(encoding="utf-8")
    readme_template = (ROOT / "templates" / "profile-README.md").read_text(encoding="utf-8")
    site = PageBuilder(HtmlCardRenderer()).build(portfolio, site_template)
    readme = PageBuilder(MarkdownTableRenderer()).build(portfolio, readme_template)

    # 두 결과가 모두 만들어진 뒤에만 파일을 쓴다 (실패하면 기존 파일이 그대로 남는다)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(site, encoding="utf-8")
    (out_dir / "profile-README.md").write_text(readme, encoding="utf-8")
    return len(portfolio)


def main() -> int:
    parser = argparse.ArgumentParser(description="포트폴리오 페이지 생성")
    parser.add_argument("--data", type=Path, default=ROOT / "data" / "projects.json")
    parser.add_argument("--out", type=Path, default=ROOT / "docs")
    args = parser.parse_args()
    try:
        count = build_all(args.data, args.out)
    except PortfolioDataError as error:
        print("[빌드 중단] 데이터에 문제가 있습니다:")
        for problem in error.problems:
            print("  -", problem)
        print("기존 페이지 파일은 바뀌지 않았습니다.")
        return 1
    print(f"[완료] 프로젝트 {count}개로 {args.out.name}/index.html, {args.out.name}/profile-README.md 생성")
    return 0


if __name__ == "__main__":
    sys.exit(main())
