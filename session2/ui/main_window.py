
import os
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

from database.db_manager import DatabaseManager
from models.material import Material
from ui.styles import (
    COLOR_BG_PRIMARY, COLOR_BG_SECONDARY, COLOR_ACCENT, COLOR_ACCENT_HOVER,
    COLOR_ROW_LOW, COLOR_ROW_HIGH, COLOR_ROW_NORMAL, COLOR_ROW_SELECTED,
    FONT_FAMILY, FONT_NORMAL, FONT_SMALL, FONT_BOLD, FONT_HEADER, FONT_TITLE,
    MIN_WIDTH, MIN_HEIGHT, PAGE_SIZE, THUMB_SIZE,
)


_RESOURCES = os.path.join(os.path.dirname(__file__), '..', 'resources')

class MainWindow(tk.Tk):

    def __init__(self, db: DatabaseManager) -> None:
        super().__init__()

        self._db = db
        self._current_page = 1
        self._all_materials: list[Material] = []
        self._filtered_materials: list[Material] = []
        self._selected_ids: set[int] = set()
        self._image_cache: dict[str, ImageTk.PhotoImage] = {}
        self._placeholder_image: ImageTk.PhotoImage | None = None


        self.edit_window_open: bool = False

        self._setup_window()
        self._load_placeholder()
        self._build_ui()
        self._load_data()





    def _setup_window(self) -> None:
        self.title('Большая пачка — Управление материалами')
        self.configure(bg=COLOR_BG_PRIMARY)
        self.minsize(MIN_WIDTH, MIN_HEIGHT)
        self.geometry(f'{MIN_WIDTH}x{MIN_HEIGHT + 60}')

        icon_path = os.path.join(_RESOURCES, 'icon.ico')
        if os.path.exists(icon_path):
            try:
                self.iconbitmap(icon_path)
            except Exception:
                pass

    def _load_placeholder(self) -> None:
        path = os.path.join(_RESOURCES, 'picture.png')
        try:
            img = Image.open(path).resize(THUMB_SIZE, Image.LANCZOS)
            self._placeholder_image = ImageTk.PhotoImage(img)
        except Exception:
            self._placeholder_image = None





    def _build_ui(self) -> None:
        self._build_header()
        self._build_toolbar()
        self._build_counter_row()
        self._build_table()
        self._build_pagination()

    def _build_header(self) -> None:
        header_frame = tk.Frame(self, bg=COLOR_BG_SECONDARY, height=64)
        header_frame.pack(fill='x', side='top')
        header_frame.pack_propagate(False)

        logo_path = os.path.join(_RESOURCES, 'logo.png')
        if os.path.exists(logo_path):
            try:
                img = Image.open(logo_path).resize((180, 52), Image.LANCZOS)
                self._logo_image = ImageTk.PhotoImage(img)
                tk.Label(header_frame, image=self._logo_image,
                         bg=COLOR_BG_SECONDARY).pack(side='left', padx=12, pady=6)
            except Exception:
                pass

        tk.Label(
            header_frame,
            text='Управление материалами',
            font=FONT_HEADER,
            bg=COLOR_BG_SECONDARY,
            fg='#222222',
        ).pack(side='left', padx=4)

    def _build_toolbar(self) -> None:
        toolbar = tk.Frame(self, bg=COLOR_BG_PRIMARY, pady=6)
        toolbar.pack(fill='x', padx=10)


        tk.Label(toolbar, text='Поиск:', font=FONT_NORMAL,
                 bg=COLOR_BG_PRIMARY).grid(row=0, column=0, sticky='w', padx=(0, 4))
        self._search_var = tk.StringVar()
        self._search_var.trace_add('write', self._on_filter_change)
        search_entry = tk.Entry(toolbar, textvariable=self._search_var,
                                font=FONT_NORMAL, width=28)
        search_entry.grid(row=0, column=1, sticky='w', padx=(0, 16))


        tk.Label(toolbar, text='Сортировка:', font=FONT_NORMAL,
                 bg=COLOR_BG_PRIMARY).grid(row=0, column=2, sticky='w', padx=(0, 4))
        self._sort_options = [
            ('Наименование (А→Я)', 'title', True),
            ('Наименование (Я→А)', 'title', False),
            ('Остаток (мин→макс)', 'quantity', True),
            ('Остаток (макс→мин)', 'quantity', False),
            ('Стоимость (мин→макс)', 'price', True),
            ('Стоимость (макс→мин)', 'price', False),
        ]
        self._sort_var = tk.StringVar(value=self._sort_options[0][0])
        sort_cb = ttk.Combobox(
            toolbar,
            textvariable=self._sort_var,
            values=[o[0] for o in self._sort_options],
            state='readonly',
            font=FONT_NORMAL,
            width=22,
        )
        sort_cb.grid(row=0, column=3, sticky='w', padx=(0, 16))
        sort_cb.bind('<<ComboboxSelected>>', self._on_filter_change)


        tk.Label(toolbar, text='Тип:', font=FONT_NORMAL,
                 bg=COLOR_BG_PRIMARY).grid(row=0, column=4, sticky='w', padx=(0, 4))
        self._type_var = tk.StringVar(value='Все типы')
        self._type_cb = ttk.Combobox(
            toolbar,
            textvariable=self._type_var,
            state='readonly',
            font=FONT_NORMAL,
            width=16,
        )
        self._type_cb.grid(row=0, column=5, sticky='w', padx=(0, 16))
        self._type_cb.bind('<<ComboboxSelected>>', self._on_filter_change)


        add_btn = tk.Button(
            toolbar,
            text='+ Добавить материал',
            font=FONT_BOLD,
            bg=COLOR_ACCENT,
            fg='white',
            activebackground=COLOR_ACCENT_HOVER,
            activeforeground='white',
            bd=0,
            padx=10,
            pady=4,
            cursor='hand2',
            command=self._open_add_window,
        )
        add_btn.grid(row=0, column=6, sticky='e', padx=(8, 0))
        toolbar.columnconfigure(6, weight=1)

    def _build_counter_row(self) -> None:
        row = tk.Frame(self, bg=COLOR_BG_PRIMARY)
        row.pack(fill='x', padx=10, pady=(2, 0))

        self._counter_label = tk.Label(
            row, text='', font=FONT_SMALL, bg=COLOR_BG_PRIMARY, fg='#555555'
        )
        self._counter_label.pack(side='left')


        self._bulk_btn = tk.Button(
            row,
            text='Изменить минимальное количество',
            font=FONT_SMALL,
            bg='#555555',
            fg='white',
            bd=0,
            padx=8,
            pady=3,
            cursor='hand2',
            command=self._open_bulk_min_qty_dialog,
        )


    def _build_table(self) -> None:
        table_frame = tk.Frame(self, bg=COLOR_BG_PRIMARY)
        table_frame.pack(fill='both', expand=True, padx=10, pady=4)


        columns = ('title', 'type', 'quantity', 'min_qty', 'price', 'unit')
        self._tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show='tree headings',
            selectmode='extended',
        )


        style = ttk.Style(self)
        style.configure('Treeview',
                        font=FONT_NORMAL,
                        rowheight=52,
                        background=COLOR_BG_PRIMARY,
                        fieldbackground=COLOR_BG_PRIMARY)
        style.configure('Treeview.Heading',
                        font=FONT_BOLD,
                        background=COLOR_BG_SECONDARY,
                        foreground='#222222')
        style.map('Treeview', background=[('selected', COLOR_ROW_SELECTED)])


        self._tree.heading('#0', text='Фото')
        self._tree.column('#0', width=54, minwidth=54,
                          stretch=False, anchor='center')

        col_config = [
            ('title',    'Наименование', 220, True),
            ('type',     'Тип',         100, False),
            ('quantity', 'Остаток',     80,  False),
            ('min_qty',  'Мин. кол.',   80,  False),
            ('price',    'Цена (руб.)', 110, False),
            ('unit',     'Ед. изм.',    70,  False),
        ]
        for col_id, heading, width, stretch in col_config:
            self._tree.heading(col_id, text=heading)
            self._tree.column(col_id, width=width, minwidth=width,
                              stretch=stretch, anchor='center')
        self._tree.column('title', anchor='w')


        self._tree.tag_configure('low',    background=COLOR_ROW_LOW)
        self._tree.tag_configure('high',   background=COLOR_ROW_HIGH)
        self._tree.tag_configure('normal', background=COLOR_ROW_NORMAL)


        vsb = ttk.Scrollbar(table_frame, orient='vertical', command=self._tree.yview)
        self._tree.configure(yscrollcommand=vsb.set)

        self._tree.pack(side='left', fill='both', expand=True)
        vsb.pack(side='right', fill='y')


        self._tree.bind('<Double-1>', self._on_row_double_click)
        self._tree.bind('<<TreeviewSelect>>', self._on_selection_change)

    def _build_pagination(self) -> None:
        self._pagination_frame = tk.Frame(self, bg=COLOR_BG_PRIMARY, pady=6)
        self._pagination_frame.pack(fill='x', padx=10)





    def _load_data(self) -> None:
        types = self._db.get_all_material_types()
        type_names = ['Все типы'] + [t['name'] for t in types]
        self._type_cb['values'] = type_names
        self._type_var.set('Все типы')
        self._type_map = {t['name']: t['id'] for t in types}

        self._apply_filters()

    def _apply_filters(self, *_) -> None:
        self._current_page = 1
        self._selected_ids.clear()
        self._refresh_list()

    def _on_filter_change(self, *_) -> None:
        self._apply_filters()

    def _refresh_list(self) -> None:
        search = self._search_var.get().strip()
        type_name = self._type_var.get()
        type_id = self._type_map.get(type_name) if type_name != 'Все типы' else None

        sort_label = self._sort_var.get()
        sort_col, sort_asc = 'title', True
        for label, col, asc in self._sort_options:
            if label == sort_label:
                sort_col, sort_asc = col, asc
                break

        self._filtered_materials = self._db.get_materials(
            search=search,
            type_id=type_id,
            sort_column=sort_col,
            sort_asc=sort_asc,
        )
        total_db = self._db.get_total_count()
        self._counter_label.config(
            text=f'Показано: {len(self._filtered_materials)} из {total_db}'
        )

        self._render_page()
        self._update_pagination()

    def _render_page(self) -> None:
        self._tree.delete(*self._tree.get_children())
        self._image_cache.clear()

        start = (self._current_page - 1) * PAGE_SIZE
        end = start + PAGE_SIZE
        page_items = self._filtered_materials[start:end]

        for mat in page_items:
            photo = self._load_thumb(mat.image)
            tag = self._row_tag(mat)
            self._tree.insert(
                '', 'end',
                iid=str(mat.id),
                image=photo,
                text='',
                values=(
                    mat.title,
                    mat.material_type_name,
                    mat.quantity,
                    mat.min_quantity,
                    f'{mat.price:,.2f}',
                    mat.unit,
                ),
                tags=(tag,),
            )

            if photo:
                self._image_cache[str(mat.id)] = photo


        for mid in self._selected_ids:
            iid = str(mid)
            if self._tree.exists(iid):
                self._tree.selection_add(iid)

    def _load_thumb(self, image_name: str | None) -> ImageTk.PhotoImage | None:
        if not image_name:
            return self._placeholder_image
        image_name = os.path.basename(image_name.replace('\\', '/'))
        path = os.path.join(_RESOURCES, 'materials', image_name)
        if not os.path.exists(path):
            return self._placeholder_image
        try:
            img = Image.open(path).resize(THUMB_SIZE, Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            return photo
        except Exception:
            return self._placeholder_image

    @staticmethod
    def _row_tag(mat: Material) -> str:
        if mat.needs_restock:
            return 'low'
        if mat.is_overstocked:
            return 'high'
        return 'normal'





    def _update_pagination(self) -> None:
        for widget in self._pagination_frame.winfo_children():
            widget.destroy()

        total = len(self._filtered_materials)
        total_pages = max(1, -(-total // PAGE_SIZE))

        def _go(page: int) -> None:
            self._current_page = page
            self._render_page()
            self._update_pagination()

        btn_cfg = dict(
            font=FONT_SMALL, bd=1, padx=6, pady=2, cursor='hand2'
        )


        prev_btn = tk.Button(
            self._pagination_frame, text='◄', **btn_cfg, relief='solid',
            state='normal' if self._current_page > 1 else 'disabled',
            command=lambda: _go(self._current_page - 1),
        )
        prev_btn.pack(side='left', padx=2)


        pages_to_show = self._visible_pages(self._current_page, total_pages)
        prev_shown = None
        for p in pages_to_show:
            if prev_shown is not None and p - prev_shown > 1:
                tk.Label(self._pagination_frame, text='…',
                         font=FONT_SMALL, bg=COLOR_BG_PRIMARY).pack(side='left')
            is_current = (p == self._current_page)
            btn = tk.Button(
                self._pagination_frame,
                text=str(p),
                **btn_cfg,
                bg=COLOR_ACCENT if is_current else COLOR_BG_PRIMARY,
                fg='white' if is_current else '#222222',
                relief='flat' if is_current else 'solid',
                command=lambda pg=p: _go(pg),
            )
            btn.pack(side='left', padx=2)
            prev_shown = p


        next_btn = tk.Button(
            self._pagination_frame, text='►', **btn_cfg, relief='solid',
            state='normal' if self._current_page < total_pages else 'disabled',
            command=lambda: _go(self._current_page + 1),
        )
        next_btn.pack(side='left', padx=2)

    @staticmethod
    def _visible_pages(current: int, total: int) -> list[int]:
        if total <= 7:
            return list(range(1, total + 1))
        pages = set()
        pages.add(1)
        pages.add(total)
        for delta in range(-2, 3):
            p = current + delta
            if 1 <= p <= total:
                pages.add(p)
        return sorted(pages)





    def _on_row_double_click(self, event: tk.Event) -> None:
        item = self._tree.identify_row(event.y)
        if not item:
            return
        try:
            material_id = int(item)
        except ValueError:
            return
        self._open_edit_window(material_id)

    def _on_selection_change(self, _event: tk.Event) -> None:
        selected_iids = self._tree.selection()
        self._selected_ids = {int(iid) for iid in selected_iids if iid.isdigit()}

        if len(self._selected_ids) > 1:
            self._bulk_btn.config(
                text=f'Изменить минимальное количество ({len(self._selected_ids)} выбрано)'
            )
            self._bulk_btn.pack(side='right', padx=8)
        else:
            self._bulk_btn.pack_forget()





    def _open_add_window(self) -> None:
        if self.edit_window_open:
            messagebox.showwarning(
                'Окно редактирования открыто',
                'Пожалуйста, закройте текущее окно редактирования перед открытием нового.',
            )
            return
        from ui.material_edit_window import MaterialEditWindow
        MaterialEditWindow(self, self._db, material_id=None)

    def _open_edit_window(self, material_id: int) -> None:
        if self.edit_window_open:
            messagebox.showwarning(
                'Окно редактирования открыто',
                'Пожалуйста, закройте текущее окно редактирования перед открытием нового.',
            )
            return
        from ui.material_edit_window import MaterialEditWindow
        MaterialEditWindow(self, self._db, material_id=material_id)

    def _open_bulk_min_qty_dialog(self) -> None:
        if not self._selected_ids:
            return


        selected_materials = [
            m for m in self._filtered_materials if m.id in self._selected_ids
        ]
        default_value = max(m.min_quantity for m in selected_materials)

        dialog = tk.Toplevel(self)
        dialog.title('Изменить минимальное количество')
        dialog.configure(bg=COLOR_BG_PRIMARY)
        dialog.resizable(False, False)
        dialog.grab_set()
        dialog.transient(self)

        tk.Label(
            dialog,
            text=f'Новое минимальное количество для {len(self._selected_ids)} материалов:',
            font=FONT_NORMAL,
            bg=COLOR_BG_PRIMARY,
        ).pack(padx=20, pady=(16, 4))

        qty_var = tk.StringVar(value=str(default_value))
        entry = tk.Entry(dialog, textvariable=qty_var, font=FONT_NORMAL, width=14)
        entry.pack(padx=20, pady=4)
        entry.select_range(0, 'end')
        entry.focus_set()

        def _apply() -> None:
            value_str = qty_var.get().strip()
            if not value_str.isdigit() or int(value_str) < 0:
                messagebox.showerror(
                    'Ошибка ввода',
                    'Минимальное количество должно быть неотрицательным целым числом.',
                    parent=dialog,
                )
                return
            new_val = int(value_str)
            self._db.update_min_quantity_bulk(list(self._selected_ids), new_val)
            dialog.destroy()
            self._selected_ids.clear()
            self._refresh_list()

        btn_frame = tk.Frame(dialog, bg=COLOR_BG_PRIMARY)
        btn_frame.pack(pady=12)
        tk.Button(
            btn_frame, text='Изменить', font=FONT_BOLD,
            bg=COLOR_ACCENT, fg='white', bd=0, padx=12, pady=4,
            cursor='hand2', command=_apply,
        ).pack(side='left', padx=6)
        tk.Button(
            btn_frame, text='Отмена', font=FONT_NORMAL,
            bg='#888888', fg='white', bd=0, padx=12, pady=4,
            cursor='hand2', command=dialog.destroy,
        ).pack(side='left', padx=6)

        dialog.bind('<Return>', lambda _: _apply())
        dialog.bind('<Escape>', lambda _: dialog.destroy())





    def refresh(self) -> None:
        types = self._db.get_all_material_types()
        type_names = ['Все типы'] + [t['name'] for t in types]
        self._type_cb['values'] = type_names
        self._type_map = {t['name']: t['id'] for t in types}
        self._refresh_list()
