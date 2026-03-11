#!/usr/bin/env python3
"""
OCAF - OpenClaw CLI-Anything Factory
使用 MiniMax LLM 生成高质量 Skills
"""

import os
import sys
import json
import subprocess
import requests
from pathlib import Path
from typing import Optional, List, Dict, Any
import typer
from rich.console import Console
from rich.table import Table

# OCAF 根目录
OCAF_ROOT = Path(__file__).parent
SKILLS_REGISTRY = OCAF_ROOT / "skills_registry"

app = typer.Typer(help="OCAF - OpenClaw CLI-Anything Factory (LLM Powered)")
console = Console()


class OCAFError(Exception):
    """OCAF 基础异常"""
    pass


class ToolNotFoundError(OCAFError):
    """工具未找到异常"""
    pass


def find_executable(name: str) -> Optional[str]:
    """查找可执行文件路径"""
    try:
        result = subprocess.run(
            ["where", name] if sys.platform == "win32" else ["which", name],
            capture_output=True,
            text=True,
            shell=True
        )
        if result.returncode == 0:
            return result.stdout.strip().split('\n')[0]
    except Exception:
        pass
    return None


def get_tool_help(tool_name: str, executable: str = None) -> str:
    """获取工具的帮助信息
    
    Args:
        tool_name: 工具名称
        executable: 可选，指定可执行文件路径
    """
    if executable:
        exe_path = executable
    else:
        exe_path = find_executable(tool_name)
        if not exe_path:
            raise ToolNotFoundError(f"Tool '{tool_name}' not found in PATH")
    
    # 尝试多种帮助选项
    help_options = ['--help', '-h', 'help', '-?', '--version']
    
    for option in help_options:
        try:
            result = subprocess.run(
                [exe_path, option],
                capture_output=True,
                text=True,
                shell=True,
                timeout=30
            )
            if result.returncode in [0, 1] and result.stdout:
                return result.stdout + result.stderr
        except subprocess.TimeoutExpired:
            continue
        except Exception:
            continue
    
    raise OCAFError(f"Could not get help for '{tool_name}'")


def call_minimax_api(prompt: str, api_key: str, group_id: str = None) -> str:
    """调用 MiniMax API 生成内容"""
    url = f"https://api.minimax.chat/v1/text/chatcompletion_pro?GroupId={group_id}"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "abab6.5s-chat",
        "tokens_to_generate": 2048,
        "temperature": 0.7,
        "top_p": 0.9,
        "stream": False,
        "reply_constraints": {
            "sender_type": "BOT",
            "sender_name": "MM智能助理"
        },
        "messages": [
            {"sender_type": "USER", "sender_name": "user", "text": prompt}
        ],
        "bot_setting": [
            {
                "bot_name": "MM智能助理",
                "content": "你是一个专业的CLI工具Skill生成器。请根据用户提供的CLI帮助文档，生成符合OpenClaw规范的Skill定义JSON。只输出JSON，不要有其他内容。"
            }
        ],
        "sample_messages": []
    }
    
    response = requests.post(url, headers=headers, json=data, timeout=60)
    
    if response.status_code == 200:
        result = response.json()
        if 'reply' in result and result['reply']:
            return result['reply']
        elif 'choices' in result and result['choices'] and len(result['choices']) > 0:
            return result['choices'][0]['messages'][0]['text']
        else:
            raise OCAFError(f"API返回格式异常: {result}")
    else:
        raise OCAFError(f"API调用失败: {response.status_code} - {response.text}")


def generate_skill_with_llm(tool_name: str, help_text: str, executable: str, api_key: str, group_id: str = None) -> Dict[str, str]:
    """使用 LLM 生成高质量 Skill"""
    
    # 构建 prompt
    prompt = f"""请为 CLI 工具 "{tool_name}" 生成一个 OpenClaw Skill 定义。

工具路径: {executable}

帮助文档:
{help_text[:3000]}

请生成以下格式的 JSON 输出（只输出 JSON，不要其他内容）:
{{
  "name": "{tool_name}",
  "description": "工具描述",
  "version": "1.0.0",
  "commands": {{
    "命令名": {{
      "description": "命令描述",
      "params": [
        {{"name": "参数名", "type": "string|boolean|number", "required": false, "description": "参数描述"}}
      ]
    }}
  }}
}}

只输出 JSON，不要有其他内容。"""
    
    try:
        # 调用 API
        json_str = call_minimax_api(prompt, api_key, group_id)
        
        # 解析 JSON
        # 尝试提取 JSON 部分
        if '```json' in json_str:
            json_str = json_str.split('```json')[1].split('```')[0]
        elif '```' in json_str:
            json_str = json_str.split('```')[1].split('```')[0]
        
        skill_data = json.loads(json_str.strip())
        
        # 生成 skill.yaml
        skill_yaml = f"""name: {skill_data.get('name', tool_name)}
description: {skill_data.get('description', f'Auto-generated Skill for {tool_name}')}
version: {skill_data.get('version', '1.0.0')}
author: OCAF (LLM Generated)
executable: {executable}
commands:
"""
        
        commands = skill_data.get('commands', {})
        for cmd_name, cmd_info in commands.items():
            skill_yaml += f"  {cmd_name}:\n"
            skill_yaml += f"    description: {cmd_info.get('description', '')}\n"
            params = cmd_info.get('params', [])
            if params:
                skill_yaml += "    params:\n"
                for param in params:
                    skill_yaml += f"      - name: {param.get('name', '')}\n"
                    skill_yaml += f"        type: {param.get('type', 'string')}\n"
                    skill_yaml += f"        required: {param.get('required', False)}\n"
                    skill_yaml += f"        description: {param.get('description', '')}\n"
        
        # 生成 index.js
        index_js = f'''/**
 * {tool_name.title()} Skill for OpenClaw
 * LLM-generated by OCAF
 */

const {{ spawn }} = require('child_process');

const {tool_name.upper()}_PATH = '{executable.replace("\\\\", "\\\\\\\\")}';

function exec{tool_name.title()}(args, cwd = process.cwd()) {{
    return new Promise((resolve, reject) => {{
        console.log(`[{tool_name}] Executing: {tool_name} ${{args.join(' ')}}`);
        const isWindows = process.platform === 'win32';
        const proc = spawn(isWindows ? 'cmd' : {tool_name.upper()}_PATH,
            isWindows ? ['/c', {tool_name.upper()}_PATH, ...args] : args,
            {{ cwd, stdio: ['pipe', 'pipe', 'pipe'], windowsHide: true }});
        
        let stdout = '', stderr = '';
        proc.stdout.on('data', d => stdout += d);
        proc.stderr.on('data', d => stderr += d);
        
        proc.on('close', code => {{
            if (code === 0) resolve({{ success: true, stdout, stderr }});
            else reject({{ success: false, code, error: stderr || stdout }});
        }});
        proc.on('error', err => reject({{ success: false, error: err.message }}));
    }});
}}

module.exports = async function skillHandler(params, context) {{
    const {{ command, ...commandParams }} = params;
    
    if (!command) {{
        return exec{tool_name.title()}(['--help']);
    }}
    
    // Auto-generated command handler
    return exec{tool_name.title()}([command]);
}};
'''
        
        # 生成 package.json
        package_json = f'''{{
  "name": "@openclaw/{tool_name}-skill",
  "version": "1.0.0",
  "description": "LLM-generated Skill for {tool_name}",
  "main": "index.js",
  "author": "OCAF (LLM Generated)",
  "license": "MIT",
  "dependencies": {{}},
  "keywords": ["openclaw", "skill", "{tool_name}"]
}}
'''
        
        return {
            "skill.yaml": skill_yaml,
            "index.js": index_js,
            "package.json": package_json
        }
        
    except Exception as e:
        console.print(f"[yellow]LLM 生成失败，回退到规则解析: {e}[/yellow]")
        return generate_skill_schema_fallback(tool_name, help_text, executable)


def generate_skill_schema_fallback(tool_name: str, help_text: str, executable: str) -> Dict[str, str]:
    """回退：使用规则解析生成 Skill"""
    commands = {}
    
    lines = help_text.split('\n')
    for line in lines:
        line = line.strip()
        if line and not line.startswith('-') and not line.startswith(' '):
            parts = line.split()
            if parts:
                cmd = parts[0]
                if len(parts) > 1:
                    desc = ' '.join(parts[1:])
                else:
                    desc = "Command"
                commands[cmd] = desc[:100]
    
    skill_yaml = f"""name: {tool_name}
description: Auto-generated Skill for {tool_name}
version: 1.0.0
author: OCAF (Auto-generated)
executable: {executable}
commands:
"""
    
    for cmd, desc in commands.items():
        skill_yaml += f"  {cmd}:\n    description: {desc}\n"
    
    index_js = f'''/**
 * {tool_name.title()} Skill for OpenClaw
 * Auto-generated by OCAF
 */

const {{ spawn }} = require('child_process');

const {tool_name.upper()}_PATH = '{executable.replace("\\\\", "\\\\\\\\")}';

function exec{tool_name.title()}(args, cwd = process.cwd()) {{
    return new Promise((resolve, reject) => {{
        console.log(`[{tool_name}] Executing: {tool_name} ${{args.join(' ')}}`);
        const isWindows = process.platform === 'win32';
        const proc = spawn(isWindows ? 'cmd' : {tool_name.upper()}_PATH,
            isWindows ? ['/c', {tool_name.upper()}_PATH, ...args] : args,
            {{ cwd, stdio: ['pipe', 'pipe', 'pipe'], windowsHide: true }});
        
        let stdout = '', stderr = '';
        proc.stdout.on('data', d => stdout += d);
        proc.stderr.on('data', d => stderr += d);
        
        proc.on('close', code => {{
            if (code === 0) resolve({{ success: true, stdout, stderr }});
            else reject({{ success: false, code, error: stderr || stdout }});
        }});
        proc.on('error', err => reject({{ success: false, error: err.message }}));
    }});
}}

module.exports = async function skillHandler(params, context) {{
    const {{ command, ...commandParams }} = params;
    
    if (!command) {{
        return exec{tool_name.title()}(['--help']);
    }}
    
    return exec{tool_name.title()}([command]);
}};
'''
    
    package_json = f'''{{
  "name": "@openclaw/{tool_name}-skill",
  "version": "1.0.0",
  "description": "Auto-generated Skill for {tool_name}",
  "main": "index.js",
  "author": "OCAF (Auto-generated)",
  "license": "MIT",
  "dependencies": {{}},
  "keywords": ["openclaw", "skill", "{tool_name}"]
}}
'''
    
    return {
        "skill.yaml": skill_yaml,
        "index.js": index_js,
        "package.json": package_json
    }


@app.command()
def init():
    """初始化 OCAF 项目结构"""
    console.print("[bold blue]Initializing OCAF...[/bold blue]")
    
    dirs = [
        SKILLS_REGISTRY / "pending",
        SKILLS_REGISTRY / "verified",
        OCAF_ROOT / "templates",
        OCAF_ROOT / "cache",
    ]
    
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        console.print(f"  Created: {d.relative_to(OCAF_ROOT)}")
    
    console.print("[bold green]✓ OCAF initialized successfully![/bold green]")


@app.command()
def list():
    """列出所有已注册的 Skills"""
    table = Table(title="OCAF Skills Registry")
    table.add_column("Name", style="cyan")
    table.add_column("Status", style="yellow")
    table.add_column("Path", style="dim")
    
    for status_dir in ["pending", "verified"]:
        dir_path = SKILLS_REGISTRY / status_dir
        if dir_path.exists():
            for skill_dir in dir_path.iterdir():
                if skill_dir.is_dir():
                    table.add_row(
                        skill_dir.name,
                        status_dir,
                        str(skill_dir.relative_to(OCAF_ROOT))
                    )
    
    console.print(table)


@app.command()
def gen(tool_name: str, output_dir: Optional[str] = None, use_llm: bool = True, executable_path: Optional[str] = None):
    """生成单个工具的 Skill
    
    Args:
        tool_name: 工具名称
        output_dir: 输出目录
        use_llm: 是否使用 LLM 生成
        executable_path: 可选，指定可执行文件路径（用于工具不在 PATH 中的情况）
    """
    console.print(f"[bold blue]Generating Skill for: {tool_name}[/bold blue]")
    
    # 检查工具是否存在
    if executable_path:
        # 使用指定的路径
        if Path(executable_path).exists():
            executable = executable_path
        else:
            console.print(f"[bold red]✗ Executable not found: {executable_path}[/bold red]")
            raise ToolNotFoundError(f"Executable '{executable_path}' not found")
    else:
        executable = find_executable(tool_name)
        if not executable:
            console.print(f"[bold red]✗ Tool '{tool_name}' not found in PATH[/bold red]")
            raise ToolNotFoundError(f"Tool '{tool_name}' not found")
    
    console.print(f"  Found: {executable}")
    
    # 获取帮助信息
    console.print(f"  Fetching help info...")
    try:
        help_text = get_tool_help(tool_name)
    except OCAFError as e:
        console.print(f"[bold red]✗ {e}[/bold red]")
        raise
    
    # 获取 API Key
    api_key = os.environ.get('MINIMAX_API_KEY')
    group_id = os.environ.get('MINIMAX_GROUP_ID', '2023955126070284511')
    
    # 生成 Skill
    if use_llm and api_key:
        console.print(f"  Using MiniMax LLM to generate skill...")
        try:
            skill = generate_skill_with_llm(tool_name, help_text, executable, api_key, group_id)
            console.print(f"  [green]✓ LLM generation successful![/green]")
        except Exception as e:
            console.print(f"  [yellow]⚠ LLM failed: {e}, using fallback[/yellow]")
            skill = generate_skill_schema_fallback(tool_name, help_text, executable)
    else:
        if not api_key:
            console.print(f"  [yellow]⚠ No MINIMAX_API_KEY, using rule-based generation[/yellow]")
        skill = generate_skill_schema_fallback(tool_name, help_text, executable)
    
    # 保存 Skill
    output_path = Path(output_dir) if output_dir else SKILLS_REGISTRY / "pending" / f"{tool_name}-skill"
    output_path.mkdir(parents=True, exist_ok=True)
    
    for filename, content in skill.items():
        file_path = output_path / filename
        file_path.write_text(content, encoding='utf-8')
        console.print(f"  Written: {file_path.name}")
    
    console.print(f"[bold green]✓ Skill generated: {output_path.name}[/bold green]")


@app.command()
def batch(input_file: str, use_llm: bool = True):
    """批量生成 Skills"""
    console.print(f"[bold blue]Batch generating from: {input_file}[/bold blue]")
    
    tools_file = Path(input_file)
    if not tools_file.exists():
        console.print(f"[bold red]✗ File not found: {input_file}[/bold red]")
        raise FileNotFoundError(input_file)
    
    tools = [line.strip() for line in tools_file.read_text(encoding='utf-8').split('\n') if line.strip() and not line.strip().startswith('#')]
    
    console.print(f"  Found {len(tools)} tools to process")
    
    api_key = os.environ.get('MINIMAX_API_KEY')
    if use_llm and not api_key:
        console.print(f"  [yellow]⚠ No MINIMAX_API_KEY, using rule-based generation[/yellow]")
    
    success_count = 0
    failed_count = 0
    
    for tool in tools:
        try:
            gen(tool, use_llm=use_llm)
            success_count += 1
        except Exception as e:
            console.print(f"[bold red]✗ Failed: {tool} - {e}[/bold red]")
            failed_count += 1
    
    console.print(f"\n[bold]Summary:[/bold]")
    console.print(f"  [green]Success: {success_count}[/green]")
    console.print(f"  [red]Failed: {failed_count}[/red]")


@app.command()
def test(tool_name: str):
    """测试已生成的 Skill"""
    console.print(f"[bold blue]Testing Skill: {tool_name}[/bold blue]")
    
    skill_dirs = [
        SKILLS_REGISTRY / "pending" / f"{tool_name}-skill",
        SKILLS_REGISTRY / "verified" / f"{tool_name}-skill",
    ]
    
    skill_dir = None
    for d in skill_dirs:
        if d.exists():
            skill_dir = d
            break
    
    if not skill_dir:
        console.print(f"[bold red]✗ Skill '{tool_name}' not found[/bold red]")
        raise FileNotFoundError(f"Skill '{tool_name}' not found")
    
    index_js = skill_dir / "index.js"
    if not index_js.exists():
        console.print(f"[bold red]✗ index.js not found[/bold red]")
        raise FileNotFoundError("index.js not found")
    
    console.print(f"  Running syntax check...")
    
    result = subprocess.run(
        ["node", "--check", str(index_js)],
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        console.print(f"[bold green]✓ Syntax valid[/bold green]")
    else:
        console.print(f"[bold red]✗ Syntax error: {result.stderr}[/bold red]")
        raise Exception(result.stderr)


if __name__ == "__main__":
    app()
