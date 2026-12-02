"""Offline Plotly figures shared by Streamlit and the benchmark runner."""

from html import escape

import pandas as pd
import plotly.graph_objects as go
from plotly.io import to_html

from .experiments import SUMMARY_METRICS
from .search import ANNEALING, FIRST, RESTART, STEEPEST, Frame, Result
from .tsp import Instance, Tour

INK = "#10201e"
MUTED = "#5b6e6a"
GRID = "#edf2f0"
AXIS = "#cfdcd8"
TEAL = "#0b7066"
EMBER = "#c2410c"
DEPOT = "#f59f5b"
FONT = "Inter, system-ui, -apple-system, Segoe UI, sans-serif"
# Categorical order checked for color-vision-deficiency separation (all pairs) on a white surface.
COLORS = {STEEPEST: "#0a9e85", FIRST: "#2563c9", RESTART: "#9b8cf0", ANNEALING: "#e8590c"}
MAP_CONFIG = {"displaylogo": False, "scrollZoom": True, "modeBarButtonsToRemove": ["lasso2d", "select2d"]}
CHART_CONFIG = {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]}


def _figure(height: int, x: str = "", y: str = "", *, map_view: bool = False) -> go.Figure:
    figure = go.Figure()
    axis = {"gridcolor": GRID, "zeroline": False, "fixedrange": False, "showline": True, "linecolor": AXIS,
            "ticks": "outside", "tickcolor": AXIS, "ticklen": 4, "tickfont": {"color": MUTED, "size": 12},
            "title_font": {"color": MUTED, "size": 12.5}, "title_standoff": 10}
    figure.update_layout(
        template="plotly_white", height=height, paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        font={"family": FONT, "size": 13, "color": INK},
        margin={"t": 40, "l": 12, "r": 18, "b": 12},
        legend={"orientation": "h", "x": 0, "xanchor": "left", "y": 1.02, "yanchor": "bottom",
                "font": {"size": 12.5, "color": INK}, "bgcolor": "rgba(0,0,0,0)", "itemsizing": "constant"},
        xaxis={"title": x, **axis}, yaxis={"title": y, **axis},
        hoverlabel={"font": {"family": FONT, "size": 13, "color": INK}, "bgcolor": "#ffffff", "bordercolor": AXIS},
        dragmode="pan" if map_view else "zoom", bargap=0.28, bargroupgap=0.08,
    )
    return figure


def _edges(instance: Instance, tour: Tour) -> set[tuple[int, int]]:
    loop = instance.closed(tour)
    return {tuple(sorted((a, b))) for a, b in zip(loop, loop[1:])}


def _draw_edges(figure: go.Figure, instance: Instance, edges: set, name: str, color: str, dash: str) -> None:
    x, y = [], []
    for a, b in sorted(edges):
        x.extend((instance.points[a][0], instance.points[b][0], None))
        y.extend((instance.points[a][1], instance.points[b][1], None))
    if x:
        figure.add_scatter(x=x, y=y, mode="lines", line={"color": color, "dash": dash, "width": 3},
                           name=name, hoverinfo="skip")


def route_figure(
    instance: Instance,
    tour: Tour | None = None,
    *,
    name: str = "Route",
    color: str = TEAL,
    labels: bool = True,
    before: Tour | None = None,
    worse: bool = False,
    height: int = 400,
) -> go.Figure:
    fig = _figure(height, "X coordinate", "Y coordinate", map_view=True)
    if tour is not None:
        x, y = zip(*instance.route_points(tour))
        fig.add_scatter(x=x, y=y, mode="lines", line={"color": color, "width": 9}, opacity=0.12,
                        showlegend=False, hoverinfo="skip")
        fig.add_scatter(x=x, y=y, mode="lines", line={"color": color, "width": 2.75},
                        name=name, hoverinfo="skip", opacity=0.95 if before is None else 0.38)
        if before is not None:
            original, updated = _edges(instance, before), _edges(instance, tour)
            _draw_edges(fig, instance, original - updated, "Removed", "#94a3a0", "dot")
            _draw_edges(fig, instance, updated - original, "Added", EMBER if worse else TEAL, "solid")
    visit = {stop: i for i, stop in enumerate(tour or (), start=1)}
    stops = instance.stops
    if stops:
        x, y = zip(*(instance.points[i] for i in stops))
        fig.add_scatter(
            x=x, y=y, mode="markers+text" if labels else "markers", name="Delivery stops",
            marker={"color": "#ffffff", "size": 11 if labels else 7, "line": {"color": INK, "width": 2}},
            text=[str(i + 1) for i in stops], textposition="top center",
            textfont={"size": 11.5, "color": MUTED},
            customdata=[f"Stop {i + 1}" + (f" · Visit {visit[i]}" if i in visit else "") for i in stops],
            hovertemplate="%{customdata}<br>X %{x:.2f} · Y %{y:.2f}<extra></extra>",
        )
    if instance.depot is not None:
        x, y = instance.points[instance.depot]
        fig.add_scatter(
            x=[x], y=[y], mode="markers+text" if labels else "markers", text=["Depot"],
            textposition="top center", name="Depot",
            marker={"color": DEPOT, "size": 17, "symbol": "diamond", "line": {"color": INK, "width": 2}},
            textfont={"size": 12, "color": INK},
            hovertemplate="Depot %{text}<br>X %{x:.2f} · Y %{y:.2f}<extra></extra>" if not labels
            else "Depot<br>X %{x:.2f} · Y %{y:.2f}<extra></extra>",
        )
    fig.update_yaxes(scaleanchor="x", scaleratio=1)
    if instance.points:
        xs, ys = zip(*instance.points)
        padding = max(2, (max(max(xs) - min(xs), max(ys) - min(ys))) * 0.12)
        fig.update_xaxes(range=(min(xs) - padding, max(xs) + padding))
        fig.update_yaxes(range=(min(ys) - padding, max(ys) + padding))
    fig.update_layout(uirevision=(instance.points, instance.depot).__repr__())
    return fig


def progress_figure(results: tuple[Result, ...], measure: str, frame: Frame | None = None) -> go.Figure:
    names = {"current_distance": "Current distance", "best_distance": "Best-so-far distance", "temperature": "Temperature"}
    fig = _figure(350, "Neighbor evaluations", names[measure])
    for result in results:
        frames = [item for item in result.frames if getattr(item, measure) is not None]
        if not frames:
            continue
        color = COLORS[result.algorithm]
        fig.add_scatter(
            x=[item.evaluation for item in frames], y=[getattr(item, measure) for item in frames],
            mode="lines+markers" if len(frames) < 3 else "lines",
            line={"color": color, "width": 2, "shape": "linear" if measure == "temperature" else "hv"},
            name=result.algorithm, hovertemplate="%{x:,} evaluations<br>%{y:.4g}<extra>%{fullData.name}</extra>",
        )
        if measure != "temperature":
            for item in frames:
                if item.event == "Restart":
                    fig.add_vline(x=item.evaluation, line_dash="dot", line_color=color, opacity=0.45)
    if frame is not None:
        fig.add_vline(x=frame.evaluation, line_color=MUTED, line_dash="dash", line_width=1.5)
    fig.update_xaxes(rangemode="tozero")
    return fig


def comparison_bar(results: tuple[Result, ...], metric: str, label: str) -> go.Figure:
    fig = _figure(320, y=label)
    fig.add_bar(
        x=[result.algorithm for result in results], y=[getattr(result, metric) for result in results],
        marker_color=[COLORS[result.algorithm] for result in results],
        marker_cornerradius=4, marker_line_width=0,
        hovertemplate="%{x}<br>%{y:,.3f}<extra></extra>",
    )
    fig.update_yaxes(rangemode="tozero")
    return fig


def benchmark_figure(summary: pd.DataFrame, metric: str) -> go.Figure:
    fig = _figure(360, "Total locations (including depot)", SUMMARY_METRICS[metric])
    selected = summary.loc[(summary["metric"] == metric) & summary["mean"].notna()]
    for method, group in selected.groupby("algorithm", sort=False):
        fig.add_bar(x=group["map_size"].astype(str), y=group["mean"], name=method,
                    marker_color=COLORS[method], marker_cornerradius=4, marker_line_width=0,
                    hovertemplate="%{x} locations<br>%{y:,.3f}<extra>%{fullData.name}</extra>")
    fig.update_layout(barmode="group")
    fig.update_xaxes(type="category", categoryorder="array",
                     categoryarray=[str(size) for size in sorted(selected["map_size"].unique())])
    fig.update_yaxes(rangemode="tozero")
    return fig


def benchmark_html(summary: pd.DataFrame) -> str:
    figures = []
    for i, (name, title) in enumerate(SUMMARY_METRICS.items()):
        if not (summary["metric"].eq(name) & summary["mean"].notna()).any():
            continue
        figures.append(f"<h2>{escape(title)}</h2>")
        figures.append(to_html(
            benchmark_figure(summary, name), full_html=False, include_plotlyjs=True if not i else False,
            config=CHART_CONFIG,
        ))
    return (
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" '
        'content="width=device-width, initial-scale=1"><title>Route Lab benchmark charts</title>'
        '<style>body{font:16px Inter,system-ui,sans-serif;color:#10201e;max-width:1050px;margin:2rem auto;padding:1rem}'
        'h1{letter-spacing:-.03em}h2{margin-top:2rem;font-size:1.15rem;color:#073b35}</style><h1>Delivery Route Optimization Lab</h1>'
        '<p>Benchmark means across paired trials. Exact metrics appear only where the optimum is known.</p>'
        + "".join(figures) + "</html>"
    )
