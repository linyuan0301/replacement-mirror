from typing import Dict, Any

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box

console = Console()

BAR_WIDTH = 20
RISK_COLORS = {'HIGH': 'red', 'MEDIUM': 'yellow', 'LOW': 'green'}
RISK_MESSAGES = {
    'HIGH': '你描述的大部分工作正在被 AI 快速覆盖，考虑往判断 / 关系 / 创意方向转移',
    'MEDIUM': '你有一定的乘数边界，但可替代部分不少，保持警觉',
    'LOW': '你的工作中有明显的人类乘数优势，AI 是你的放大器而不是替代者',
}
TYPE_LABELS = {
    'replaceable': '[red]可替代[/red]',
    'multiplier': '[green]乘数型[/green]',
    'mixed': '[yellow]混合型[/yellow]',
    'neutral': '[dim]中性[/dim]',
}


def _bar(score: float, char: str, color: str) -> Text:
    filled = max(0, min(BAR_WIDTH, round(score * BAR_WIDTH)))
    empty = BAR_WIDTH - filled
    t = Text()
    t.append(char * filled, style=color)
    t.append('░' * empty, style='dim')
    return t


def render(result: Dict[str, Any]) -> None:
    # Title
    title = Text()
    title.append('🪞 Replacement Mirror', style='bold white on dark_blue')
    console.print()
    console.print(title, justify='center')
    console.print()

    # Segment distribution table
    table = Table(
        box=box.SIMPLE_HEAD,
        show_header=True,
        header_style='bold cyan',
        expand=True,
    )
    table.add_column('任务片段', max_width=32, no_wrap=True)
    table.add_column('替代风险', width=22)
    table.add_column('乘数价值', width=22)
    table.add_column('类型', width=8)

    for seg in result['segments']:
        desc = seg['text'][:30] + ('…' if len(seg['text']) > 30 else '')
        rep_bar = _bar(seg['replacement'], '█', 'red')
        mul_bar = _bar(seg['multiplier'], '▓', 'green')
        label = TYPE_LABELS.get(seg['type'], seg['type'])
        table.add_row(desc, rep_bar, mul_bar, label)

    console.print(table)

    # Summary panel
    risk = result['risk_level']
    edge_color = RISK_COLORS[risk]

    summary = Text()
    summary.append('Overall Replacement Risk: ', style='bold')
    summary.append(f"{result['overall_replacement'] * 100:.1f}%\n", style='bold red')
    summary.append('Overall Multiplier Value: ', style='bold')
    summary.append(f"{result['overall_multiplier'] * 100:.1f}%\n", style='bold green')
    summary.append('\n⚡ multiplier_edge: ', style='bold')
    summary.append(
        f"{result['multiplier_edge']:.2f}  [{risk}]",
        style=f'bold {edge_color}',
    )

    console.print(Panel(summary, title='[bold]Summary[/bold]', border_style=edge_color))

    # Risk interpretation
    msg = RISK_MESSAGES[risk]
    console.print(
        Panel(
            Text(msg, style=f'bold {edge_color}'),
            title=f'[bold {edge_color}]风险解读[/bold {edge_color}]',
            border_style=edge_color,
        )
    )

    # Hit word lists
    hit_table = Table(box=box.SIMPLE, show_header=True, header_style='bold')
    hit_table.add_column('可替代词 (AI 覆盖)', style='red', min_width=28)
    hit_table.add_column('乘数词 (人类优势)', style='green', min_width=28)

    rep_hits = result['replaceable_hits']
    mul_hits = result['multiplier_hits']
    max_len = max(len(rep_hits), len(mul_hits), 1)

    for i in range(max_len):
        r_cell = f"{rep_hits[i][0]}  ({rep_hits[i][1]:.2f})" if i < len(rep_hits) else ''
        m_cell = f"{mul_hits[i][0]}  ({mul_hits[i][1]:.2f})" if i < len(mul_hits) else ''
        hit_table.add_row(r_cell, m_cell)

    console.print(Panel(hit_table, title='[bold]命中词汇[/bold]', border_style='cyan'))
    console.print()
