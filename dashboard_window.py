# Nama  : [Nama Mahasiswa]
# NIM   : [NIM Mahasiswa]
# Kelas : [Kelas]

from __future__ import annotations

import pandas as pd
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from chart_widget import ChartCanvas
from data_loader import get_summary, load_data

# ── Konstanta warna ───────────────────────────────────────────────────────── #

C_SIDEBAR_BG  = "#1c2434"
C_ACCENT      = "#4e79a7"
C_CONTENT_BG  = "#f5f6fa"
C_CARD_BG     = "#ffffff"
C_PANEL_BG    = "#ffffff"
C_BORDER      = "#eaecf0"
C_TEXT_DARK   = "#1c2434"
C_TEXT_MUTED  = "#8a93a8"
C_PROFIT_POS  = "#2d7d4e"
C_PROFIT_NEG  = "#c0392b"

CARD_ACCENTS  = ["#4e79a7", "#f28e2b", "#59a14f", "#b07aa1", "#76b7b2"]


# ── Komponen UI ───────────────────────────────────────────────────────────── #

class SummaryCard(QFrame):

    def __init__(self, label: str, accent: str = C_ACCENT, parent=None):
        super().__init__(parent)
        self.setObjectName("SummaryCard")
        self._accent = accent
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setFixedHeight(82)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 12, 16, 12)
        layout.setSpacing(5)

        self._lbl_title = QLabel(label)
        self._lbl_title.setObjectName("CardLabel")
        self._lbl_value = QLabel("—")
        self._lbl_value.setObjectName("CardValue")

        layout.addWidget(self._lbl_title)
        layout.addWidget(self._lbl_value)

    def set_value(self, text: str, color: str | None = None):
        self._lbl_value.setText(text)
        clr = color or C_TEXT_DARK
        self._lbl_value.setStyleSheet(f"font-size: 20px; font-weight: 700; color: {clr};")

    def paintEvent(self, event):  # noqa: N802
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(self._accent))
        p.drawRoundedRect(0, 14, 3, self.height() - 28, 2, 2)
        p.end()


class HSeparator(QFrame):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.HLine)
        self.setFrameShadow(QFrame.Plain)
        self.setFixedHeight(1)
        self.setStyleSheet(f"background: {C_BORDER}; border: none;")


# ── DashboardWindow ───────────────────────────────────────────────────────── #

class DashboardWindow(QMainWindow):

    CHART_OPTIONS = [
        "Sales & Profit per Category",
        "Sales & Profit per Region",
        "Sales & Profit per Sub-Category",
        "Tren per Bulan",
        "Tren per Kuartal",
        "Distribusi Segment & Ship Mode",
        "Scatter: Discount vs Profit",
        "Scatter: Sales vs Profit",
    ]

    def __init__(self, csv_path: str = "superstore.csv"):
        super().__init__()
        self.setWindowTitle("Superstore Sales Dashboard")
        self.setMinimumSize(1340, 860)

        self.df_full: pd.DataFrame = load_data(csv_path)
        self.df:      pd.DataFrame = self.df_full.copy()

        self._build_ui()
        self._apply_styles()
        self._populate_filters()
        self._refresh_all()

    # ── Build UI ─────────────────────────────────────────────────────────── #

    def _build_ui(self):
        root = QWidget()
        root.setObjectName("CentralWidget")
        self.setCentralWidget(root)

        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        outer.addWidget(self._build_sidebar())

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setStyleSheet(
            "QScrollArea { background: #f5f6fa; border: none; }"
            "QScrollArea > QWidget > QWidget { background: #f5f6fa; }"
        )

        content = QWidget()
        content.setObjectName("ScrollContent")
        content.setMinimumWidth(900)
        content.setLayout(self._build_main_area())

        scroll.setWidget(content)
        outer.addWidget(scroll, stretch=1)

    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(228)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(22, 28, 22, 22)
        layout.setSpacing(0)

        layout.addWidget(self._label("Superstore\nSales", "AppTitle"))
        layout.addSpacing(6)
        layout.addWidget(self._label("Dashboard Analytics", "AppSub"))
        layout.addSpacing(28)
        layout.addWidget(HSeparator())
        layout.addSpacing(22)
        layout.addWidget(self._label("FILTER DATA", "SectionLabel"))
        layout.addSpacing(14)

        self.cb_year     = self._make_combo()
        self.cb_region   = self._make_combo()
        self.cb_category = self._make_combo()
        self.cb_segment  = self._make_combo()

        for lbl_text, cb in [
            ("Tahun",    self.cb_year),
            ("Region",   self.cb_region),
            ("Category", self.cb_category),
            ("Segment",  self.cb_segment),
        ]:
            layout.addWidget(self._label(lbl_text, "FilterLabel"))
            layout.addSpacing(4)
            layout.addWidget(cb)
            layout.addSpacing(14)

        layout.addSpacing(6)
        btn_refresh = QPushButton("↻  Refresh")
        btn_refresh.setObjectName("BtnPrimary")
        btn_refresh.setCursor(Qt.PointingHandCursor)
        btn_refresh.clicked.connect(self._refresh_all)
        layout.addWidget(btn_refresh)

        layout.addStretch()
        layout.addWidget(HSeparator())
        layout.addSpacing(14)

        info = QLabel("Superstore Sales\nKaggle · ishanshrivastava28\n\n~9,994 transaksi\n4 region  ·  3 kategori")
        info.setObjectName("SidebarInfo")
        info.setWordWrap(True)
        layout.addWidget(info)

        return sidebar

    def _build_main_area(self) -> QVBoxLayout:
        layout = QVBoxLayout()
        layout.setContentsMargins(28, 26, 28, 28)
        layout.setSpacing(18)

        layout.addLayout(self._build_topbar())
        layout.addLayout(self._build_summary_row())

        chart_panel = self._build_chart_panel()
        chart_panel.setMinimumHeight(480)
        layout.addWidget(chart_panel)

        table_panel = self._build_table_panel()
        table_panel.setMinimumHeight(320)
        layout.addWidget(table_panel)

        layout.addStretch()
        return layout

    def _build_topbar(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        layout.setSpacing(12)
        layout.addWidget(self._label("Overview", "PageTitle"))
        layout.addStretch()
        layout.addWidget(self._label("Tampilan chart:", "TopbarLabel"))

        self.cb_chart_type = QComboBox()
        self.cb_chart_type.setObjectName("TopbarCombo")
        self.cb_chart_type.addItems(self.CHART_OPTIONS)
        self.cb_chart_type.setMinimumWidth(272)
        self.cb_chart_type.setMinimumHeight(34)
        self.cb_chart_type.currentIndexChanged.connect(self._update_charts)
        layout.addWidget(self.cb_chart_type)

        return layout

    def _build_summary_row(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        layout.setSpacing(14)

        self._cards: list[SummaryCard] = [
            SummaryCard(lbl, accent=CARD_ACCENTS[i])
            for i, lbl in enumerate(
                ["Total Orders", "Total Sales", "Total Profit", "Customers", "Profit Margin"]
            )
        ]
        for card in self._cards:
            layout.addWidget(card)

        (
            self.card_orders, self.card_sales, self.card_profit,
            self.card_customers, self.card_margin,
        ) = self._cards

        return layout

    def _build_chart_panel(self) -> QFrame:
        panel  = QFrame()
        panel.setObjectName("Panel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        header = QHBoxLayout()
        header.setSpacing(10)
        header.addWidget(self._label("Visualisasi", "PanelTitle"))
        header.addStretch()

        for text, attr in [("↓ Simpan Kiri", "chart_left"), ("↓ Simpan Kanan", "chart_right")]:
            btn = QPushButton(text)
            btn.setObjectName("BtnOutline")
            btn.setCursor(Qt.PointingHandCursor)
            btn.setMinimumHeight(30)
            btn.clicked.connect(lambda _, a=attr: self._export_chart(getattr(self, a)))
            header.addWidget(btn)

        layout.addLayout(header)
        layout.addWidget(HSeparator())

        charts_row = QHBoxLayout()
        charts_row.setSpacing(18)
        self.chart_left  = ChartCanvas()
        self.chart_right = ChartCanvas()
        charts_row.addWidget(self.chart_left,  stretch=1)
        charts_row.addWidget(self.chart_right, stretch=1)
        layout.addLayout(charts_row, stretch=1)

        return panel

    def _build_table_panel(self) -> QFrame:
        panel  = QFrame()
        panel.setObjectName("Panel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)

        header = QHBoxLayout()
        self._lbl_row_count = QLabel("")
        self._lbl_row_count.setObjectName("RowCount")
        header.addWidget(self._label("Data Transaksi", "PanelTitle"))
        header.addStretch()
        header.addWidget(self._lbl_row_count)
        layout.addLayout(header)
        layout.addWidget(HSeparator())

        self.table = QTableWidget()
        self.table.setObjectName("DataTable")
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setHighlightSections(False)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(28)
        self.table.setShowGrid(False)
        self.table.setMinimumHeight(160)
        layout.addWidget(self.table)

        return panel

    # ── Helpers ──────────────────────────────────────────────────────────── #

    @staticmethod
    def _label(text: str, object_name: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName(object_name)
        return lbl

    @staticmethod
    def _make_combo() -> QComboBox:
        cb = QComboBox()
        cb.setObjectName("FilterCombo")
        cb.setMinimumHeight(34)
        return cb

    # ── Logic ────────────────────────────────────────────────────────────── #

    def _populate_filters(self):
        self.cb_year.blockSignals(True)
        self.cb_year.clear()
        self.cb_year.addItem("Semua Tahun")
        if "Year" in self.df_full.columns:
            years = sorted(self.df_full["Year"].dropna().unique().astype(int).tolist())
            self.cb_year.addItems([str(y) for y in years])
        self.cb_year.blockSignals(False)
        self.cb_year.currentIndexChanged.connect(self._refresh_all)

        for cb, col, all_label in [
            (self.cb_region,   "Region",   "Semua Region"),
            (self.cb_category, "Category", "Semua Category"),
            (self.cb_segment,  "Segment",  "Semua Segment"),
        ]:
            cb.blockSignals(True)
            cb.clear()
            cb.addItem(all_label)
            if col in self.df_full.columns:
                cb.addItems(sorted(self.df_full[col].dropna().unique().tolist()))
            cb.blockSignals(False)
            cb.currentIndexChanged.connect(self._refresh_all)

    def _apply_filters(self) -> pd.DataFrame:
        df = self.df_full.copy()

        sel_year = self.cb_year.currentText()
        if sel_year != "Semua Tahun" and "Year" in df.columns:
            try:
                df = df[df["Year"] == int(sel_year)]
            except ValueError:
                pass

        for cb, col, all_label in [
            (self.cb_region,   "Region",   "Semua Region"),
            (self.cb_category, "Category", "Semua Category"),
            (self.cb_segment,  "Segment",  "Semua Segment"),
        ]:
            sel = cb.currentText()
            if sel != all_label and col in df.columns:
                df = df[df[col] == sel]

        return df

    def _refresh_all(self):
        self.df = self._apply_filters()
        self._update_summary()
        self._update_charts()
        self._update_table()

    def _update_summary(self):
        s      = get_summary(self.df)
        profit = s["total_profit"]
        margin = s["profit_margin"]

        self.card_orders.set_value(f"{s['total_orders']:,}")
        self.card_sales.set_value(f"${s['total_sales']:,.0f}")
        self.card_profit.set_value(
            f"${profit:,.0f}",
            color=C_PROFIT_POS if profit >= 0 else C_PROFIT_NEG,
        )
        self.card_customers.set_value(f"{s['total_customers']:,}")
        self.card_margin.set_value(
            f"{margin:.1f}%",
            color=C_PROFIT_POS if margin >= 0 else C_PROFIT_NEG,
        )

    def _update_charts(self):
        idx    = self.cb_chart_type.currentIndex()
        df     = self.df
        yr     = self.cb_year.currentText()
        yr_tag = f" ({yr})" if yr != "Semua Tahun" else ""

        dispatch = {
            0: lambda: (
                self.chart_left.plot_bar(df, "Category", "Sales",   "Sales per Category"),
                self.chart_right.plot_bar(df, "Category", "Profit", "Profit per Category"),
            ),
            1: lambda: (
                self.chart_left.plot_bar(df, "Region", "Sales",   "Sales per Region"),
                self.chart_right.plot_bar(df, "Region", "Profit", "Profit per Region"),
            ),
            2: lambda: (
                self.chart_left.plot_horizontal_bar(df, "Sub-Category", "Sales",   "Sales per Sub-Category"),
                self.chart_right.plot_horizontal_bar(df, "Sub-Category", "Profit", "Profit per Sub-Category"),
            ),
            3: lambda: (
                self.chart_left.plot_line(df, "Month", "Sales",   f"Tren Sales Bulanan{yr_tag}"),
                self.chart_right.plot_line(df, "Month", "Profit", f"Tren Profit Bulanan{yr_tag}"),
            ),
            4: lambda: (
                self.chart_left.plot_line(df, "Quarter", "Sales",   f"Tren Sales per Kuartal{yr_tag}"),
                self.chart_right.plot_line(df, "Quarter", "Profit", f"Tren Profit per Kuartal{yr_tag}"),
            ),
            5: lambda: (
                self.chart_left.plot_pie(df, "Segment",   "Sales", "Distribusi per Segment"),
                self.chart_right.plot_pie(df, "Ship Mode", "Sales", "Distribusi per Ship Mode"),
            ),
            6: lambda: (
                self.chart_left.plot_scatter(df, "Discount", "Profit", "Category", "Discount vs Profit"),
                self.chart_right.plot_scatter(df, "Discount", "Sales",  "Category", "Discount vs Sales"),
            ),
            7: lambda: (
                self.chart_left.plot_scatter(df, "Sales",    "Profit", "Category", "Sales vs Profit"),
                self.chart_right.plot_scatter(df, "Quantity", "Profit", "Category", "Quantity vs Profit"),
            ),
        }
        fn = dispatch.get(idx)
        if fn:
            fn()

    def _update_table(self):
        COLS = [
            "Order Date", "Region", "Segment", "Category", "Sub-Category",
            "Product Name", "Sales", "Quantity", "Discount", "Profit",
        ]
        COL_WIDTHS = {
            "Order Date": 105, "Region": 72, "Segment": 92, "Category": 112,
            "Sub-Category": 108, "Product Name": 230, "Sales": 84,
            "Quantity": 68, "Discount": 68, "Profit": 84,
        }

        cols    = [c for c in COLS if c in self.df.columns]
        df_show = self.df[cols].head(300).copy()

        if "Order Date" in df_show.columns:
            df_show["Order Date"] = df_show["Order Date"].dt.strftime("%d %b %Y")
        for col in ("Sales", "Profit"):
            if col in df_show.columns:
                df_show[col] = df_show[col].round(2)
        if "Discount" in df_show.columns:
            df_show["Discount"] = (
                (df_show["Discount"] * 100).round(0).astype(int).astype(str) + "%"
            )
        if "Product Name" in df_show.columns:
            df_show["Product Name"] = df_show["Product Name"].str[:42]

        self.table.setUpdatesEnabled(False)
        self.table.clearContents()
        self.table.setRowCount(len(df_show))
        self.table.setColumnCount(len(cols))
        self.table.setHorizontalHeaderLabels(cols)

        for ci, col in enumerate(cols):
            self.table.setColumnWidth(ci, COL_WIDTHS.get(col, 90))

        right_cols = {"Sales", "Quantity", "Discount", "Profit"}
        profit_ci  = cols.index("Profit") if "Profit" in cols else -1
        clr_pos    = QColor(C_PROFIT_POS)
        clr_neg    = QColor(C_PROFIT_NEG)
        data_arr   = df_show.astype(str).values

        for ri, row in enumerate(data_arr):
            for ci, col in enumerate(cols):
                val = row[ci] if row[ci] not in ("nan", "NaT", "None") else ""
                item = QTableWidgetItem(val)
                item.setTextAlignment(
                    Qt.AlignVCenter | (Qt.AlignRight if col in right_cols else Qt.AlignLeft)
                )
                if ci == profit_ci:
                    try:
                        item.setForeground(clr_pos if float(val) >= 0 else clr_neg)
                    except ValueError:
                        pass
                self.table.setItem(ri, ci, item)

        self.table.setUpdatesEnabled(True)
        self._lbl_row_count.setText(f"Menampilkan {len(df_show):,} dari {len(self.df):,} baris")

    def _export_chart(self, canvas: ChartCanvas):
        path, _ = QFileDialog.getSaveFileName(self, "Simpan Chart", "chart.png", "PNG Image (*.png)")
        if path:
            canvas.fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white")

    # ── Styles ───────────────────────────────────────────────────────────── #

    def _apply_styles(self):
        self.setStyleSheet(f"""
            QMainWindow, QWidget {{
                font-family: 'Segoe UI', Arial, sans-serif;
                color: {C_TEXT_DARK};
                font-size: 12px;
            }}
            QMainWindow {{ background-color: {C_CONTENT_BG}; }}
            QWidget#CentralWidget {{ background-color: {C_CONTENT_BG}; }}
            QLabel {{ background: transparent; border: none; }}

            QWidget#Sidebar {{ background-color: {C_SIDEBAR_BG}; border: none; }}
            QLabel#AppTitle {{ font-size: 21px; font-weight: 700; color: #ffffff; }}
            QLabel#AppSub {{ font-size: 11px; color: #8b95a9; }}
            QLabel#SectionLabel {{ font-size: 10px; font-weight: 700; color: #5d6880; letter-spacing: 1.2px; }}
            QLabel#FilterLabel {{ font-size: 11.5px; color: #aab4c6; }}
            QLabel#SidebarInfo {{ font-size: 10.5px; color: #5d6880; line-height: 1.7; }}

            QComboBox#FilterCombo {{
                background-color: #263145; border: 1px solid #344157;
                border-radius: 6px; padding: 5px 10px; color: #d0d8e8; font-size: 12px;
            }}
            QComboBox#FilterCombo:hover {{ border-color: {C_ACCENT}; }}
            QComboBox#FilterCombo::drop-down {{ border: none; width: 20px; }}
            QComboBox#FilterCombo QAbstractItemView {{
                background: #263145; color: #d0d8e8;
                selection-background-color: {C_ACCENT}; border: 1px solid #344157;
            }}

            QPushButton#BtnPrimary {{
                background-color: {C_ACCENT}; color: white; border: none;
                border-radius: 6px; padding: 9px 0; font-size: 12px; font-weight: 600;
            }}
            QPushButton#BtnPrimary:hover   {{ background-color: #3e6491; }}
            QPushButton#BtnPrimary:pressed {{ background-color: #315179; }}

            QLabel#PageTitle {{ font-size: 20px; font-weight: 700; color: {C_TEXT_DARK}; }}
            QLabel#TopbarLabel {{ font-size: 12px; color: {C_TEXT_MUTED}; }}

            QComboBox#TopbarCombo {{
                background-color: white; border: 1px solid #dde1e9;
                border-radius: 6px; padding: 5px 12px; color: {C_TEXT_DARK}; font-size: 12px;
            }}
            QComboBox#TopbarCombo:hover {{ border-color: {C_ACCENT}; }}
            QComboBox#TopbarCombo::drop-down {{ border: none; width: 22px; }}
            QComboBox#TopbarCombo QAbstractItemView {{
                background: white; border: 1px solid #dde1e9;
                selection-background-color: #eef2f8; color: {C_TEXT_DARK};
            }}

            QFrame#SummaryCard {{
                background-color: {C_CARD_BG}; border-radius: 10px; border: 1px solid {C_BORDER};
            }}
            QLabel#CardLabel {{ font-size: 11px; color: {C_TEXT_MUTED}; font-weight: 500; }}
            QLabel#CardValue {{ font-size: 20px; font-weight: 700; color: {C_TEXT_DARK}; }}

            QFrame#Panel {{
                background-color: {C_PANEL_BG}; border-radius: 10px; border: 1px solid {C_BORDER};
            }}
            QLabel#PanelTitle {{ font-size: 13px; font-weight: 600; color: {C_TEXT_DARK}; }}
            QLabel#RowCount {{ font-size: 11px; color: {C_TEXT_MUTED}; }}

            QPushButton#BtnOutline {{
                background-color: transparent; border: 1px solid #dde1e9;
                border-radius: 5px; padding: 4px 14px; color: #5a6478; font-size: 11px;
            }}
            QPushButton#BtnOutline:hover {{
                background-color: #f0f4fc; border-color: {C_ACCENT}; color: {C_ACCENT};
            }}
            QPushButton#BtnOutline:pressed {{ background-color: #e4ecf8; }}

            QWidget#ScrollContent {{ background-color: {C_CONTENT_BG}; }}

            QTableWidget#DataTable {{
                background: white; border: none; font-size: 11.5px;
                gridline-color: transparent; alternate-background-color: #fafbfc;
            }}
            QHeaderView::section {{
                background-color: #f8f9fb; color: #6b7280; font-size: 11px;
                font-weight: 600; padding: 8px 10px; border: none;
                border-bottom: 1px solid {C_BORDER};
            }}
            QTableWidget#DataTable::item {{ padding: 0 10px; border-bottom: 1px solid #f4f5f7; }}
            QTableWidget#DataTable::item:selected {{ background-color: #eef2f9; color: {C_TEXT_DARK}; }}

            QScrollBar:vertical {{ width: 7px; background: transparent; margin: 0; }}
            QScrollBar::handle:vertical {{ background: #dde1e9; border-radius: 3px; min-height: 28px; }}
            QScrollBar::handle:vertical:hover {{ background: #c5cad8; }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}

            QScrollBar:horizontal {{ height: 7px; background: transparent; }}
            QScrollBar::handle:horizontal {{ background: #dde1e9; border-radius: 3px; min-width: 28px; }}
            QScrollBar::handle:horizontal:hover {{ background: #c5cad8; }}
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}
        """)