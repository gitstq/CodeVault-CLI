#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🚀 CodeVault-CLI - Lightweight Intelligent Code Snippet Management Engine
轻量级智能代码片段管理引擎

A powerful terminal-based code snippet manager with intelligent search,
tagging, syntax highlighting, and multi-language support.

Author: CodeVault Team
License: MIT
Version: 1.0.0
"""

import os
import sys
import json
import re
import hashlib
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
from functools import lru_cache
import argparse

# Try to import optional dependencies
try:
    from pygments import highlight
    from pygments.lexers import get_lexer_by_name, guess_lexer
    from pygments.formatters import TerminalFormatter
    PYGMENTS_AVAILABLE = True
except ImportError:
    PYGMENTS_AVAILABLE = False

try:
    import pyperclip
    CLIPBOARD_AVAILABLE = True
except ImportError:
    CLIPBOARD_AVAILABLE = False


@dataclass
class CodeSnippet:
    """代码片段数据模型"""
    id: str
    title: str
    code: str
    language: str
    tags: List[str]
    description: str
    created_at: str
    updated_at: str
    usage_count: int = 0
    source: str = ""

    def to_dict(self) -> Dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> 'CodeSnippet':
        return cls(**data)


class DatabaseManager:
    """SQLite数据库管理器"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """初始化数据库表"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS snippets (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    code TEXT NOT NULL,
                    language TEXT DEFAULT 'text',
                    tags TEXT DEFAULT '[]',
                    description TEXT DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    usage_count INTEGER DEFAULT 0,
                    source TEXT DEFAULT ''
                )
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_language ON snippets(language)
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_tags ON snippets(tags)
            ''')
            cursor.execute('''
                CREATE VIRTUAL TABLE IF NOT EXISTS snippets_fts USING fts5(
                    title, code, description, tags,
                    content='snippets',
                    content_rowid='rowid'
                )
            ''')
            conn.commit()

    def add_snippet(self, snippet: CodeSnippet) -> bool:
        """添加代码片段"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO snippets (id, title, code, language, tags, description,
                                        created_at, updated_at, usage_count, source)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (snippet.id, snippet.title, snippet.code, snippet.language,
                      json.dumps(snippet.tags), snippet.description, snippet.created_at,
                      snippet.updated_at, snippet.usage_count, snippet.source))
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False

    def get_snippet(self, snippet_id: str) -> Optional[CodeSnippet]:
        """获取单个代码片段"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM snippets WHERE id = ?', (snippet_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_snippet(row)
            return None

    def update_snippet(self, snippet: CodeSnippet) -> bool:
        """更新代码片段"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                snippet.updated_at = datetime.now().isoformat()
                cursor.execute('''
                    UPDATE snippets SET title=?, code=?, language=?, tags=?,
                    description=?, updated_at=?, source=? WHERE id=?
                ''', (snippet.title, snippet.code, snippet.language,
                      json.dumps(snippet.tags), snippet.description,
                      snippet.updated_at, snippet.source, snippet.id))
                conn.commit()
                return cursor.rowcount > 0
        except Exception:
            return False

    def delete_snippet(self, snippet_id: str) -> bool:
        """删除代码片段"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM snippets WHERE id = ?', (snippet_id,))
            conn.commit()
            return cursor.rowcount > 0

    def increment_usage(self, snippet_id: str):
        """增加使用计数"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE snippets SET usage_count = usage_count + 1 WHERE id = ?
            ''', (snippet_id,))
            conn.commit()

    def search_snippets(self, query: str, language: str = None, tags: List[str] = None) -> List[CodeSnippet]:
        """搜索代码片段"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            sql = 'SELECT * FROM snippets WHERE 1=1'
            params = []

            if query:
                sql += ' AND (title LIKE ? OR code LIKE ? OR description LIKE ?)'
                like_query = f'%{query}%'
                params.extend([like_query, like_query, like_query])

            if language:
                sql += ' AND language = ?'
                params.append(language)

            if tags:
                for tag in tags:
                    sql += ' AND tags LIKE ?'
                    params.append(f'%"{tag}"%')

            sql += ' ORDER BY usage_count DESC, updated_at DESC'

            cursor.execute(sql, params)
            rows = cursor.fetchall()
            return [self._row_to_snippet(row) for row in rows]

    def list_snippets(self, limit: int = 50, offset: int = 0) -> List[CodeSnippet]:
        """列出所有代码片段"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM snippets ORDER BY updated_at DESC LIMIT ? OFFSET ?
            ''', (limit, offset))
            rows = cursor.fetchall()
            return [self._row_to_snippet(row) for row in rows]

    def get_stats(self) -> Dict:
        """获取统计信息"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute('SELECT COUNT(*) FROM snippets')
            total = cursor.fetchone()[0]

            cursor.execute('SELECT language, COUNT(*) FROM snippets GROUP BY language')
            languages = dict(cursor.fetchall())

            cursor.execute('SELECT SUM(usage_count) FROM snippets')
            total_usage = cursor.fetchone()[0] or 0

            return {
                'total_snippets': total,
                'languages': languages,
                'total_usage': total_usage
            }

    def _row_to_snippet(self, row: Tuple) -> CodeSnippet:
        """将数据库行转换为CodeSnippet对象"""
        return CodeSnippet(
            id=row[0],
            title=row[1],
            code=row[2],
            language=row[3],
            tags=json.loads(row[4]),
            description=row[5],
            created_at=row[6],
            updated_at=row[7],
            usage_count=row[8],
            source=row[9]
        )


class CodeHighlighter:
    """代码高亮处理器"""

    LANGUAGE_MAP = {
        'py': 'python',
        'js': 'javascript',
        'ts': 'typescript',
        'jsx': 'jsx',
        'tsx': 'tsx',
        'cpp': 'cpp',
        'c': 'c',
        'java': 'java',
        'go': 'go',
        'rs': 'rust',
        'rb': 'ruby',
        'php': 'php',
        'sh': 'bash',
        'bash': 'bash',
        'zsh': 'bash',
        'sql': 'sql',
        'html': 'html',
        'css': 'css',
        'json': 'json',
        'yaml': 'yaml',
        'yml': 'yaml',
        'md': 'markdown',
        'dockerfile': 'docker',
    }

    @classmethod
    def highlight_code(cls, code: str, language: str) -> str:
        """高亮代码"""
        if not PYGMENTS_AVAILABLE:
            return code

        try:
            lang = cls.LANGUAGE_MAP.get(language.lower(), language.lower())
            lexer = get_lexer_by_name(lang)
            return highlight(code, lexer, TerminalFormatter())
        except Exception:
            return code

    @classmethod
    def detect_language(cls, filename: str) -> str:
        """从文件名检测语言"""
        ext = Path(filename).suffix.lstrip('.').lower()
        return cls.LANGUAGE_MAP.get(ext, ext)


class TUI:
    """终端用户界面"""

    COLORS = {
        'reset': '\033[0m',
        'bold': '\033[1m',
        'red': '\033[91m',
        'green': '\033[92m',
        'yellow': '\033[93m',
        'blue': '\033[94m',
        'magenta': '\033[95m',
        'cyan': '\033[96m',
        'white': '\033[97m',
    }

    @classmethod
    def colorize(cls, text: str, color: str) -> str:
        """为文本添加颜色"""
        return f"{cls.COLORS.get(color, '')}{text}{cls.COLORS['reset']}"

    @classmethod
    def print_header(cls, text: str):
        """打印标题"""
        print(f"\n{cls.colorize('═' * 60, 'cyan')}")
        print(cls.colorize(f"  {text}", 'bold'))
        print(f"{cls.colorize('═' * 60, 'cyan')}\n")

    @classmethod
    def print_snippet(cls, snippet: CodeSnippet, show_code: bool = True):
        """打印代码片段"""
        print(f"\n{cls.colorize('─' * 60, 'blue')}")
        print(f"{cls.colorize('📌', 'yellow')} {cls.colorize(snippet.title, 'bold')}")
        print(f"{cls.colorize('🆔', 'cyan')} ID: {snippet.id}")
        print(f"{cls.colorize('🔤', 'green')} 语言: {snippet.language}")
        print(f"{cls.colorize('🏷️', 'magenta')} 标签: {', '.join(snippet.tags) if snippet.tags else '无'}")
        print(f"{cls.colorize('📊', 'blue')} 使用次数: {snippet.usage_count}")

        if snippet.description:
            print(f"\n{cls.colorize('📝 描述:', 'cyan')}")
            print(f"  {snippet.description}")

        if show_code and snippet.code:
            print(f"\n{cls.colorize('💻 代码:', 'green')}")
            highlighted = CodeHighlighter.highlight_code(snippet.code, snippet.language)
            for line in highlighted.split('\n'):
                print(f"  {line}")

        print(f"{cls.colorize('─' * 60, 'blue')}\n")

    @classmethod
    def print_list(cls, snippets: List[CodeSnippet]):
        """打印代码片段列表"""
        if not snippets:
            print(cls.colorize("📭 没有找到代码片段", 'yellow'))
            return

        print(f"\n{cls.colorize('📋 找到', 'green')} {cls.colorize(str(len(snippets)), 'bold')} {cls.colorize('个代码片段', 'green')}\n")

        for i, snippet in enumerate(snippets, 1):
            tags_str = f" [{', '.join(snippet.tags)}]" if snippet.tags else ""
            print(f"{cls.colorize(f'{i:3d}.', 'cyan')} {cls.colorize(snippet.title, 'bold')}{cls.colorize(tags_str, 'magenta')}")
            print(f"     {cls.colorize('🆔', 'dim')} {snippet.id} | {cls.colorize('🔤', 'dim')} {snippet.language} | {cls.colorize('📊', 'dim')} 使用{snippet.usage_count}次")

    @classmethod
    def print_stats(cls, stats: Dict):
        """打印统计信息"""
        cls.print_header("📊 CodeVault 统计信息")
        print(f"{cls.colorize('📦 总代码片段数:', 'green')} {stats['total_snippets']}")
        print(f"{cls.colorize('🔢 总使用次数:', 'blue')} {stats['total_usage']}")

        if stats['languages']:
            print(f"\n{cls.colorize('🔤 语言分布:', 'cyan')}")
            for lang, count in sorted(stats['languages'].items(), key=lambda x: x[1], reverse=True):
                bar = '█' * min(count, 20)
                print(f"  {lang:12s} {bar} {count}")

    @classmethod
    def print_success(cls, message: str):
        print(cls.colorize(f"✅ {message}", 'green'))

    @classmethod
    def print_error(cls, message: str):
        print(cls.colorize(f"❌ {message}", 'red'))

    @classmethod
    def print_info(cls, message: str):
        print(cls.colorize(f"ℹ️  {message}", 'blue'))


class CodeVault:
    """CodeVault主类"""

    def __init__(self):
        self.config_dir = Path.home() / '.codevault'
        self.config_dir.mkdir(exist_ok=True)
        self.db = DatabaseManager(str(self.config_dir / 'snippets.db'))
        self.tui = TUI()

    def _generate_id(self, title: str) -> str:
        """生成唯一ID"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        hash_input = f"{title}{timestamp}"
        hash_suffix = hashlib.md5(hash_input.encode()).hexdigest()[:6]
        return f"{timestamp}-{hash_suffix}"

    def add(self, title: str = None, code: str = None, language: str = None,
            tags: str = None, description: str = None, file: str = None):
        """添加代码片段"""
        # 从文件读取代码
        if file:
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    code = f.read()
                if not language:
                    language = CodeHighlighter.detect_language(file)
                if not title:
                    title = Path(file).name
            except Exception as e:
                self.tui.print_error(f"读取文件失败: {e}")
                return False

        # 交互式输入
        if not title:
            title = input(self.tui.colorize("📌 标题: ", 'cyan')).strip()
        if not code:
            print(self.tui.colorize("💻 请输入代码 (输入空行结束):\n", 'green'))
            lines = []
            while True:
                try:
                    line = input()
                    if not line and lines and not lines[-1]:
                        break
                    lines.append(line)
                except EOFError:
                    break
            code = '\n'.join(lines[:-1] if lines and not lines[-1] else lines)
        if not language:
            language = input(self.tui.colorize("🔤 语言 (默认: text): ", 'cyan')).strip() or 'text'
        if tags is None:
            tags_input = input(self.tui.colorize("🏷️ 标签 (用逗号分隔): ", 'cyan')).strip()
            tags = [t.strip() for t in tags_input.split(',') if t.strip()]
        else:
            tags = [t.strip() for t in tags.split(',') if t.strip()]
        if not description:
            description = input(self.tui.colorize("📝 描述 (可选): ", 'cyan')).strip()

        if not title or not code:
            self.tui.print_error("标题和代码不能为空")
            return False

        snippet = CodeSnippet(
            id=self._generate_id(title),
            title=title,
            code=code,
            language=language,
            tags=tags,
            description=description,
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat(),
            source=file if file else "manual"
        )

        if self.db.add_snippet(snippet):
            self.tui.print_success(f"代码片段已添加: {snippet.id}")
            return True
        else:
            self.tui.print_error("添加失败，ID可能已存在")
            return False

    def get(self, snippet_id: str, copy: bool = False):
        """获取代码片段"""
        snippet = self.db.get_snippet(snippet_id)
        if not snippet:
            self.tui.print_error(f"未找到代码片段: {snippet_id}")
            return False

        self.db.increment_usage(snippet_id)
        self.tui.print_snippet(snippet)

        if copy and CLIPBOARD_AVAILABLE:
            pyperclip.copy(snippet.code)
            self.tui.print_success("代码已复制到剪贴板")

        return True

    def list(self, limit: int = 50):
        """列出代码片段"""
        snippets = self.db.list_snippets(limit=limit)
        self.tui.print_list(snippets)
        return True

    def search(self, query: str, language: str = None, tags: str = None):
        """搜索代码片段"""
        tag_list = [t.strip() for t in tags.split(',') if t.strip()] if tags else None
        snippets = self.db.search_snippets(query, language, tag_list)
        self.tui.print_list(snippets)
        return True

    def delete(self, snippet_id: str, force: bool = False):
        """删除代码片段"""
        if not force:
            confirm = input(self.tui.colorize(f"⚠️  确认删除 {snippet_id}? (y/N): ", 'red')).strip().lower()
            if confirm != 'y':
                self.tui.print_info("已取消删除")
                return False

        if self.db.delete_snippet(snippet_id):
            self.tui.print_success(f"已删除: {snippet_id}")
            return True
        else:
            self.tui.print_error(f"未找到: {snippet_id}")
            return False

    def stats(self):
        """显示统计信息"""
        stats = self.db.get_stats()
        self.tui.print_stats(stats)
        return True

    def export(self, output: str, format: str = 'json'):
        """导出代码片段"""
        snippets = self.db.list_snippets(limit=10000)

        if format == 'json':
            data = {
                'export_date': datetime.now().isoformat(),
                'total': len(snippets),
                'snippets': [s.to_dict() for s in snippets]
            }
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        elif format == 'markdown':
            with open(output, 'w', encoding='utf-8') as f:
                f.write(f"# CodeVault 导出\n\n")
                f.write(f"导出时间: {datetime.now().isoformat()}\n\n")
                for s in snippets:
                    f.write(f"## {s.title}\n\n")
                    f.write(f"- ID: `{s.id}`\n")
                    f.write(f"- 语言: {s.language}\n")
                    f.write(f"- 标签: {', '.join(s.tags)}\n")
                    f.write(f"- 使用次数: {s.usage_count}\n\n")
                    f.write(f"{s.description}\n\n")
                    f.write(f"```{s.language}\n{s.code}\n```\n\n")
                    f.write("---\n\n")

        self.tui.print_success(f"已导出 {len(snippets)} 个代码片段到 {output}")
        return True

    def import_snippets(self, input_file: str):
        """导入代码片段"""
        try:
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            snippets = data.get('snippets', [])
            imported = 0
            for item in snippets:
                snippet = CodeSnippet.from_dict(item)
                snippet.id = self._generate_id(snippet.title)  # 重新生成ID避免冲突
                if self.db.add_snippet(snippet):
                    imported += 1

            self.tui.print_success(f"成功导入 {imported} 个代码片段")
            return True
        except Exception as e:
            self.tui.print_error(f"导入失败: {e}")
            return False


def main():
    """主入口函数"""
    parser = argparse.ArgumentParser(
        description='🚀 CodeVault-CLI - 智能代码片段管理工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  codevault add                    # 交互式添加代码片段
  codevault add -f script.py       # 从文件添加
  codevault get <id>               # 查看代码片段
  codevault get <id> -c            # 查看并复制到剪贴板
  codevault list                   # 列出所有片段
  codevault search "function"      # 搜索代码片段
  codevault search -l python       # 按语言搜索
  codevault stats                  # 查看统计信息
  codevault export backup.json     # 导出为JSON
  codevault export docs.md -F md   # 导出为Markdown
        '''
    )

    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    # add 命令
    add_parser = subparsers.add_parser('add', help='添加代码片段')
    add_parser.add_argument('-t', '--title', help='标题')
    add_parser.add_argument('-c', '--code', help='代码内容')
    add_parser.add_argument('-l', '--language', help='编程语言')
    add_parser.add_argument('-g', '--tags', help='标签 (逗号分隔)')
    add_parser.add_argument('-d', '--description', help='描述')
    add_parser.add_argument('-f', '--file', help='从文件读取代码')

    # get 命令
    get_parser = subparsers.add_parser('get', help='获取代码片段')
    get_parser.add_argument('id', help='代码片段ID')
    get_parser.add_argument('-c', '--copy', action='store_true', help='复制到剪贴板')

    # list 命令
    list_parser = subparsers.add_parser('list', help='列出代码片段')
    list_parser.add_argument('-n', '--limit', type=int, default=50, help='限制数量')

    # search 命令
    search_parser = subparsers.add_parser('search', help='搜索代码片段')
    search_parser.add_argument('query', nargs='?', default='', help='搜索关键词')
    search_parser.add_argument('-l', '--language', help='语言过滤')
    search_parser.add_argument('-t', '--tags', help='标签过滤 (逗号分隔)')

    # delete 命令
    delete_parser = subparsers.add_parser('delete', help='删除代码片段')
    delete_parser.add_argument('id', help='代码片段ID')
    delete_parser.add_argument('-f', '--force', action='store_true', help='强制删除')

    # stats 命令
    subparsers.add_parser('stats', help='统计信息')

    # export 命令
    export_parser = subparsers.add_parser('export', help='导出代码片段')
    export_parser.add_argument('output', help='输出文件')
    export_parser.add_argument('-F', '--format', choices=['json', 'markdown'], default='json', help='导出格式')

    # import 命令
    import_parser = subparsers.add_parser('import', help='导入代码片段')
    import_parser.add_argument('input', help='输入文件')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    vault = CodeVault()

    commands = {
        'add': lambda: vault.add(args.title, args.code, args.language, args.tags, args.description, args.file),
        'get': lambda: vault.get(args.id, args.copy),
        'list': lambda: vault.list(args.limit),
        'search': lambda: vault.search(args.query, args.language, args.tags),
        'delete': lambda: vault.delete(args.id, args.force),
        'stats': vault.stats,
        'export': lambda: vault.export(args.output, args.format),
        'import': lambda: vault.import_snippets(args.input),
    }

    try:
        success = commands.get(args.command, lambda: False)()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n操作已取消")
        sys.exit(1)


if __name__ == '__main__':
    main()
