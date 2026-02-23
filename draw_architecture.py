#!/usr/bin/env python3
"""Generate Tongyi DeepResearch architecture diagram as PNG — large font edition."""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

plt.rcParams['font.family'] = ['WenQuanYi Zen Hei', 'DejaVu Sans', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False

# ── Colors ───────────────────────────────────────────────────────────────────
C = dict(
    title_bg='#1a1a2e', title_fg='#ffffff',
    entry_bg='#e3f2fd', entry_bd='#1565C0',
    sched_bg='#fff3e0', sched_bd='#E65100',
    agent_bg='#e8f5e9', agent_bd='#2E7D32',
    tool_bg='#fce4ec',  tool_bd='#C62828',
    vllm_bg='#ede7f6',  vllm_bd='#4527A0',
    web_bg='#e0f2f1',   web_bd='#00695C',
    eval_bg='#fffde7',  eval_bd='#F9A825',
    ext_bg='#f3e5f5',   ext_bd='#7B1FA2',
    arrow='#37474f',
)


def box(ax, x, y, w, h, title, lines, bg, bd, ts=18, bs=16, title_bg=None):
    """Rounded box with colored title bar."""
    # body
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.015",
                                facecolor=bg, edgecolor=bd, lw=3, zorder=2))
    # title bar height
    th = max(0.038, 0.04)
    tbg = title_bg or bd
    ax.add_patch(FancyBboxPatch((x, y + h - th), w, th,
                                boxstyle="round,pad=0.008",
                                facecolor=tbg, edgecolor=bd, lw=3, zorder=3))
    ax.text(x + w / 2, y + h - th / 2, title,
            ha='center', va='center', fontsize=ts, fontweight='bold',
            color='white', zorder=4)
    if lines:
        txt = '\n'.join(lines)
        ax.text(x + w / 2, y + (h - th) * 0.5, txt,
                ha='center', va='center', fontsize=bs,
                color='#212121', zorder=4, linespacing=1.55)


def arr(ax, x1, y1, x2, y2, color=None, lw=3, rad=0):
    color = color or C['arrow']
    style = f'arc3,rad={rad}' if rad else 'arc3,rad=0'
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color=color, lw=lw,
                                connectionstyle=style), zorder=5)


def label_box(ax, x, y, w, h, text, bg, bd, fs=14):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008",
                                facecolor=bg, edgecolor=bd, lw=2, zorder=2))
    ax.text(x + w / 2, y + h / 2, text,
            ha='center', va='center', fontsize=fs,
            color='#311B92', fontweight='bold', zorder=4, linespacing=1.4)


def main():
    fig, ax = plt.subplots(figsize=(40, 28))
    fig.patch.set_facecolor('white')
    ax.set_facecolor('white')
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')

    # ═══════════════════════════════════════════════════════════════════════════
    # TITLE
    # ═══════════════════════════════════════════════════════════════════════════
    ax.add_patch(FancyBboxPatch((0.02, 0.955), 0.96, 0.04,
                                boxstyle="round,pad=0.008",
                                facecolor=C['title_bg'], edgecolor=C['title_bg'],
                                lw=3, zorder=3))
    ax.text(0.5, 0.975, 'Tongyi DeepResearch 系统架构图',
            ha='center', va='center', fontsize=32, fontweight='bold',
            color=C['title_fg'], zorder=4)

    # ═══════════════════════════════════════════════════════════════════════════
    # 1. ENTRY POINT
    # ═══════════════════════════════════════════════════════════════════════════
    box(ax, 0.04, 0.875, 0.92, 0.07,
        '① 启动入口  run_react_infer.sh',
        ['启动 8 个 vLLM 服务 (GPU 0-7, 端口 6001-6008)  →  等待就绪  →  调用 run_multi_react.py'],
        C['entry_bg'], C['entry_bd'], ts=20, bs=18)

    arr(ax, 0.5, 0.875, 0.5, 0.845)

    # ═══════════════════════════════════════════════════════════════════════════
    # 2. SCHEDULER
    # ═══════════════════════════════════════════════════════════════════════════
    box(ax, 0.04, 0.74, 0.92, 0.105,
        '② 推理调度层  run_multi_react.py',
        ['输入: JSON/JSONL  {"question": "...", "answer": "..."}',
         '数据分片 (total_splits)  →  Round-Robin 端口分配 (粘性绑定)  →  多次 Rollout (默认 3 次)',
         'ThreadPoolExecutor (max_workers=20) 并发  →  输出: iterN.jsonl'],
        C['sched_bg'], C['sched_bd'], ts=20, bs=17)

    arr(ax, 0.5, 0.74, 0.5, 0.71)

    # ═══════════════════════════════════════════════════════════════════════════
    # 3. CORE AGENT
    # ═══════════════════════════════════════════════════════════════════════════
    box(ax, 0.04, 0.475, 0.92, 0.235,
        '③ 核心智能体  MultiTurnReactAgent  (react_agent.py, 继承自 QwenAgent.FnCallAgent)',
        [
            '',
            'ReAct 主循环:  最多 100 次 LLM 调用  │  超时 150 分钟  │  上下文上限 110K Tokens',
            '',
            'call_server(msgs, port)  →  vLLM OpenAI-Compatible API  (指数退避, 最多重试 10 次)',
            '',
            '模型输出:  <think> 推理过程 </think>  <tool_call> {"name":"...", "arguments":{}} </tool_call>',
            '',
            '解析分发:  含 <tool_call> → custom_call_tool() → <tool_response>  │  含 <answer> → 终止',
        ],
        C['agent_bg'], C['agent_bd'], ts=19, bs=16)

    # arrows agent → tools
    tool_xs = [0.135, 0.325, 0.50, 0.675, 0.865]
    for tx in tool_xs:
        arr(ax, tx, 0.475, tx, 0.44)

    # ═══════════════════════════════════════════════════════════════════════════
    # 4. TOOL LAYER
    # ═══════════════════════════════════════════════════════════════════════════
    tw = 0.17
    th = 0.155
    ty = 0.285
    tgap = 0.01
    tools = [
        ('Search', 'tool_search.py',
         ['Serper API 批量搜索', 'google.serper.dev', '支持中/英文查询', '返回 Top 10 结果']),
        ('Visit', 'tool_visit.py',
         ['Jina API 获取网页内容', '二级 LLM 生成摘要', 'EXTRACTOR_PROMPT', '结构化: evidence / summary']),
        ('Scholar', 'tool_scholar.py',
         ['Google Scholar 检索', 'Serper /scholar 端点', '并行 3 线程查询', '含引用数 / PDF 链接']),
        ('FileParser', 'tool_file.py',
         ['DocMind IDP 解析', 'PDF / DOCX / PPTX / XLSX', 'VideoAgent 音视频处理', 'SingleFileParser']),
        ('Python', 'tool_python.py',
         ['SandboxFusion 沙箱', '多端点随机负载均衡', 'timeout = 50s', '最多 8 次重试']),
    ]
    for i, (name, fname, lines) in enumerate(tools):
        tx = 0.04 + i * (tw + tgap)
        box(ax, tx, ty, tw, th,
            f'{name}',
            [fname, ''] + lines,
            C['tool_bg'], C['tool_bd'], ts=17, bs=14)

    # ═══════════════════════════════════════════════════════════════════════════
    # 5. EXTERNAL SERVICES
    # ═══════════════════════════════════════════════════════════════════════════
    ext_y = 0.225
    ext_h = 0.05
    ext_labels = [
        'Serper API\ngoogle.serper.dev',
        'Jina r.jina.ai\n+ 摘要模型 API',
        'Serper /scholar\ngoogle.serper.dev',
        'Alibaba DocMind\nIDP API',
        'SandboxFusion\n多端点集群',
    ]
    for i, label in enumerate(ext_labels):
        tx = 0.04 + i * (tw + tgap)
        label_box(ax, tx, ext_y, tw, ext_h, label,
                  C['ext_bg'], C['ext_bd'], fs=13)
        arr(ax, tx + tw / 2, ty, tx + tw / 2, ext_y + ext_h,
            color=C['ext_bd'], lw=2)

    # ═══════════════════════════════════════════════════════════════════════════
    # 6. vLLM CLUSTER
    # ═══════════════════════════════════════════════════════════════════════════
    box(ax, 0.04, 0.04, 0.56, 0.155,
        '④ vLLM 推理集群  (8 × GPU)',
        ['GPU 0 :6001    GPU 1 :6002    GPU 2 :6003    GPU 3 :6004',
         'GPU 4 :6005    GPU 5 :6006    GPU 6 :6007    GPU 7 :6008',
         '',
         '模型: Tongyi-DeepResearch-30B-A3B  (MoE, 30.5B 参数, 3.3B 激活)'],
        C['vllm_bg'], C['vllm_bd'], ts=18, bs=16)

    # arrow agent ↔ vLLM (curved)
    arr(ax, 0.10, 0.475, 0.10, 0.195, color=C['vllm_bd'], rad=-0.15)
    ax.text(0.048, 0.35, 'call_server()\nOpenAI API',
            fontsize=15, color=C['vllm_bd'], fontweight='bold',
            ha='center', va='center', zorder=6, rotation=90,
            bbox=dict(boxstyle='round,pad=0.4', fc='white', ec=C['vllm_bd'], alpha=0.95))

    # ═══════════════════════════════════════════════════════════════════════════
    # 7. WEBAGENT ECOSYSTEM
    # ═══════════════════════════════════════════════════════════════════════════
    box(ax, 0.62, 0.04, 0.34, 0.155,
        '⑤ WebAgent 生态系统',
        ['WebDancer    WebSailor (v1/v2)    WebWatcher',
         'WebShaper    WebWalker    WebLeaper    WebWeaver',
         'NestBrowse    ParallelMuse    AgentFold',
         'WebResearcher    WebResummer'],
        C['web_bg'], C['web_bd'], ts=18, bs=15)

    # ═══════════════════════════════════════════════════════════════════════════
    # 8. EVALUATION (top-right badge)
    # ═══════════════════════════════════════════════════════════════════════════
    label_box(ax, 0.72, 0.885, 0.24, 0.055,
              '评估  evaluation/\nHLE · DeepSearch · 结构化评判',
              C['eval_bg'], C['eval_bd'], fs=15)

    # ═══════════════════════════════════════════════════════════════════════════
    # DATA-FLOW ANNOTATION (right side)
    # ═══════════════════════════════════════════════════════════════════════════
    flow_x = 0.975
    flow_texts = [
        (0.91, '输入: 问题'),
        (0.79, '调度分发'),
        (0.60, 'ReAct 循环'),
        (0.36, '工具调用'),
        (0.12, '推理生成'),
    ]
    for fy, ft in flow_texts:
        ax.text(flow_x, fy, ft, fontsize=14, color='#90a4ae',
                ha='center', va='center', rotation=0, fontstyle='italic',
                zorder=1)

    # ── Save ─────────────────────────────────────────────────────────────────
    out = '/home/user/DeepResearch/architecture.png'
    fig.savefig(out, dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none', pad_inches=0.4)
    plt.close(fig)
    print(f'✓ Saved: {out}')


if __name__ == '__main__':
    main()
