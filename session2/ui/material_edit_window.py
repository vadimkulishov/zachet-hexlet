
import os
import shutil
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional
from PIL import Image, ImageTk

from database.db_manager import DatabaseManager
from models.material import Material
from ui.styles import (
    COLOR_BG_PRIMARY, COLOR_BG_SECONDARY, COLOR_ACCENT, COLOR_ACCENT_HOVER,
    FONT_FAMILY, FONT_NORMAL, FONT_SMALL, FONT_BOLD, FONT_TITLE, THUMB_SIZE,
)

_RESOURCES = os.path.join(os.path.dirname(__file__), '..', 'resources')

class MaterialEditWindow(tk.Toplevel):

    def __init__(self, parent, db: DatabaseManager,
                 material_id: Optional[int]) -> None:
        super().__init__(parent)

        self._db = db
        self._parent = parent
        self._material_id = material_id
        self._is_new = material_id is None
        self._current_image_name: Optional[str] = None
        self._preview_photo: Optional[ImageTk.PhotoImage] = None
        self._supplier_rows: list[dict] = []
        self._mousewheel_bound = False


        parent.edit_window_open = True

        self.title('Добавить материал' if self._is_new else 'Редактировать материал')
        self.configure(bg=COLOR_BG_PRIMARY)
        self.resizable(True, True)
        self.minsize(680, 560)
        self.geometry('720x640')
        self.transient(parent)
        self.grab_set()
        self.protocol('WM_DELETE_WINDOW', self._on_close)

        self._build_ui()

        if not self._is_new:
            self._load_material()


        self._title_entry.focus_set()





    def _build_ui(self) -> None:

        header = tk.Frame(self, bg=COLOR_BG_SECONDARY, height=50)
        header.pack(fill='x')
        header.pack_propagate(False)
        tk.Label(
            header,
            text='Добавить материал' if self._is_new else 'Редактировать материал',
            font=FONT_TITLE,
            bg=COLOR_BG_SECONDARY,
            fg='#222222',
        ).pack(side='left', padx=16, pady=10)


        canvas = tk.Canvas(self, bg=COLOR_BG_PRIMARY, highlightthickness=0)
        vsb = ttk.Scrollbar(self, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side='right', fill='y')
        canvas.pack(fill='both', expand=True)

        self._content_frame = tk.Frame(canvas, bg=COLOR_BG_PRIMARY)
        canvas_window = canvas.create_window((0, 0), window=self._content_frame, anchor='nw')

        def _on_frame_resize(event):
            canvas.configure(scrollregion=canvas.bbox('all'))
            canvas.itemconfig(canvas_window, width=event.width)

        self._content_frame.bind('<Configure>', _on_frame_resize)
        canvas.bind('<Configure>', lambda e: canvas.itemconfig(canvas_window, width=e.width))


        def _on_mousewheel(event):
            if canvas.winfo_exists():
                canvas.yview_scroll(int(-1 * (event.delta / 120)), 'units')

        self._on_mousewheel = _on_mousewheel
        canvas.bind_all('<MouseWheel>', self._on_mousewheel)
        self._mousewheel_bound = True

        self._build_form(self._content_frame)
        self._build_supplier_section(self._content_frame)
        self._build_purchase_info(self._content_frame)
        self._build_buttons(self._content_frame)

    def _build_form(self, parent: tk.Frame) -> None:
        form = tk.LabelFrame(parent, text='Данные материала',
                             font=FONT_BOLD, bg=COLOR_BG_PRIMARY, padx=12, pady=8)
        form.pack(fill='x', padx=16, pady=(12, 4))


        left = tk.Frame(form, bg=COLOR_BG_PRIMARY)
        left.pack(side='left', fill='both', expand=True)
        right = tk.Frame(form, bg=COLOR_BG_PRIMARY, width=130)
        right.pack(side='right', fill='y', padx=(12, 0))

        def _row(container, label_text, row_num):
            tk.Label(container, text=label_text, font=FONT_NORMAL,
                     bg=COLOR_BG_PRIMARY, anchor='e', width=20).grid(
                row=row_num, column=0, sticky='e', padx=(0, 8), pady=3)


        _row(left, 'Наименование *:', 0)
        self._title_var = tk.StringVar()
        self._title_entry = tk.Entry(left, textvariable=self._title_var,
                                     font=FONT_NORMAL, width=30)
        self._title_entry.grid(row=0, column=1, sticky='ew', pady=3)


        _row(left, 'Тип материала *:', 1)
        types = self._db.get_all_material_types()
        self._type_names = [t['name'] for t in types]
        self._type_var = tk.StringVar()
        type_cb = ttk.Combobox(left, textvariable=self._type_var,
                                values=self._type_names, state='readonly',
                                font=FONT_NORMAL, width=28)
        type_cb.grid(row=1, column=1, sticky='ew', pady=3)
        if self._type_names:
            self._type_var.set(self._type_names[0])


        _row(left, 'Количество на складе *:', 2)
        self._qty_var = tk.StringVar(value='0')
        qty_entry = tk.Entry(left, textvariable=self._qty_var,
                              font=FONT_NORMAL, width=16)
        qty_entry.grid(row=2, column=1, sticky='w', pady=3)
        self._qty_var.trace_add('write', self._update_purchase_info)


        _row(left, 'Единица измерения:', 3)
        self._unit_var = tk.StringVar()
        tk.Entry(left, textvariable=self._unit_var,
                 font=FONT_NORMAL, width=16).grid(row=3, column=1, sticky='w', pady=3)


        _row(left, 'Кол-во в упаковке *:', 4)
        self._pkg_qty_var = tk.StringVar(value='1')
        tk.Entry(left, textvariable=self._pkg_qty_var,
                 font=FONT_NORMAL, width=16).grid(row=4, column=1, sticky='w', pady=3)
        self._pkg_qty_var.trace_add('write', self._update_purchase_info)


        _row(left, 'Мин. количество *:', 5)
        self._min_qty_var = tk.StringVar(value='0')
        tk.Entry(left, textvariable=self._min_qty_var,
                 font=FONT_NORMAL, width=16).grid(row=5, column=1, sticky='w', pady=3)
        self._min_qty_var.trace_add('write', self._update_purchase_info)


        _row(left, 'Стоимость (руб.) *:', 6)
        self._price_var = tk.StringVar(value='0.00')
        tk.Entry(left, textvariable=self._price_var,
                 font=FONT_NORMAL, width=16).grid(row=6, column=1, sticky='w', pady=3)
        self._price_var.trace_add('write', self._update_purchase_info)


        _row(left, 'Описание:', 7)
        self._desc_text = tk.Text(left, font=FONT_NORMAL, width=30, height=4,
                                   wrap='word', relief='solid', bd=1)
        self._desc_text.grid(row=7, column=1, sticky='ew', pady=3)

        left.columnconfigure(1, weight=1)


        tk.Label(right, text='Изображение', font=FONT_SMALL,
                 bg=COLOR_BG_PRIMARY).pack(pady=(4, 4))

        self._img_label = tk.Label(right, bg='#EEEEEE', width=100, height=100,
                                    relief='solid', bd=1)
        self._img_label.pack()
        self._img_label.config(image=self._get_placeholder())

        tk.Button(
            right, text='Выбрать фото',
            font=FONT_SMALL, bg='#888888', fg='white', bd=0,
            padx=6, pady=3, cursor='hand2',
            command=self._choose_image,
        ).pack(pady=(6, 0))

        tk.Button(
            right, text='Удалить фото',
            font=FONT_SMALL, bg='#AAAAAA', fg='white', bd=0,
            padx=6, pady=3, cursor='hand2',
            command=self._remove_image,
        ).pack(pady=(4, 0))

    def _build_supplier_section(self, parent: tk.Frame) -> None:
        frame = tk.LabelFrame(parent, text='Возможные поставщики',
                               font=FONT_BOLD, bg=COLOR_BG_PRIMARY, padx=12, pady=8)
        frame.pack(fill='x', padx=16, pady=4)


        columns = ('name', 'type', 'inn')
        self._sup_tree = ttk.Treeview(frame, columns=columns, show='headings', height=5)
        self._sup_tree.heading('name', text='Наименование')
        self._sup_tree.heading('type', text='Тип')
        self._sup_tree.heading('inn',  text='ИНН')
        self._sup_tree.column('name', width=240, stretch=True)
        self._sup_tree.column('type', width=80,  stretch=False)
        self._sup_tree.column('inn',  width=120, stretch=False)
        self._sup_tree.pack(fill='x', pady=(0, 6))

        btn_row = tk.Frame(frame, bg=COLOR_BG_PRIMARY)
        btn_row.pack(fill='x')


        all_suppliers = self._db.get_all_suppliers()
        self._all_supplier_names = [s.name for s in all_suppliers]
        self._all_supplier_map = {s.name: s for s in all_suppliers}

        self._add_sup_var = tk.StringVar()
        self._add_sup_cb = ttk.Combobox(
            btn_row, textvariable=self._add_sup_var,
            values=self._all_supplier_names, font=FONT_NORMAL, width=28,
        )
        self._add_sup_cb.pack(side='left', padx=(0, 6))
        self._add_sup_cb.bind('<KeyRelease>', self._filter_supplier_dropdown)

        tk.Button(
            btn_row, text='+ Добавить поставщика',
            font=FONT_SMALL, bg=COLOR_ACCENT, fg='white', bd=0,
            padx=8, pady=3, cursor='hand2',
            command=self._add_supplier,
        ).pack(side='left', padx=(0, 6))

        tk.Button(
            btn_row, text='Удалить выбранного',
            font=FONT_SMALL, bg='#888888', fg='white', bd=0,
            padx=8, pady=3, cursor='hand2',
            command=self._remove_supplier,
        ).pack(side='left')

    def _build_purchase_info(self, parent: tk.Frame) -> None:
        self._purchase_frame = tk.LabelFrame(
            parent, text='Минимальная партия закупки',
            font=FONT_BOLD, bg=COLOR_BG_PRIMARY, padx=12, pady=8
        )
        self._purchase_frame.pack(fill='x', padx=16, pady=4)

        self._purchase_label = tk.Label(
            self._purchase_frame,
            text='—',
            font=FONT_NORMAL,
            bg=COLOR_BG_PRIMARY,
            justify='left',
        )
        self._purchase_label.pack(anchor='w')

    def _build_buttons(self, parent: tk.Frame) -> None:
        btn_frame = tk.Frame(parent, bg=COLOR_BG_PRIMARY, pady=12)
        btn_frame.pack(fill='x', padx=16)

        tk.Button(
            btn_frame, text='Сохранить',
            font=FONT_BOLD, bg=COLOR_ACCENT, fg='white', bd=0,
            padx=14, pady=6, cursor='hand2',
            command=self._save,
        ).pack(side='left', padx=(0, 8))

        if not self._is_new:
            tk.Button(
                btn_frame, text='Удалить',
                font=FONT_BOLD, bg='#cc3333', fg='white', bd=0,
                padx=14, pady=6, cursor='hand2',
                command=self._delete,
            ).pack(side='left', padx=(0, 8))

        tk.Button(
            btn_frame, text='Отмена',
            font=FONT_NORMAL, bg='#888888', fg='white', bd=0,
            padx=14, pady=6, cursor='hand2',
            command=self._on_close,
        ).pack(side='left')





    def _load_material(self) -> None:
        mat = self._db.get_material_by_id(self._material_id)
        if not mat:
            messagebox.showerror('Ошибка', 'Материал не найден в базе данных.')
            self._on_close()
            return

        self._title_var.set(mat.title)
        if mat.material_type_name in self._type_names:
            self._type_var.set(mat.material_type_name)
        self._qty_var.set(str(mat.quantity))
        self._unit_var.set(mat.unit)
        self._pkg_qty_var.set(str(mat.package_quantity))
        self._min_qty_var.set(str(mat.min_quantity))
        self._price_var.set(f'{mat.price:.2f}')
        if mat.description:
            self._desc_text.insert('1.0', mat.description)

        self._current_image_name = mat.image
        self._refresh_image_preview()
        self._update_purchase_info()


        suppliers = self._db.get_suppliers_for_material(self._material_id)
        for s in suppliers:
            self._supplier_rows.append({'id': s.id, 'name': s.name})
            self._sup_tree.insert('', 'end', iid=str(s.id),
                                   values=(s.name, s.supplier_type or '', s.inn or ''))





    def _get_placeholder(self) -> Optional[ImageTk.PhotoImage]:
        path = os.path.join(_RESOURCES, 'picture.png')
        try:
            img = Image.open(path).resize((100, 100), Image.LANCZOS)
            self._placeholder_photo = ImageTk.PhotoImage(img)
            return self._placeholder_photo
        except Exception:
            return None

    def _choose_image(self) -> None:
        path = filedialog.askopenfilename(
            title='Выбрать изображение',
            filetypes=[('Изображения', '*.png *.jpg *.jpeg *.gif *.bmp'), ('Все файлы', '*.*')],
        )
        if not path:
            return
        filename = os.path.basename(path)
        dest = os.path.join(_RESOURCES, 'materials', filename)
        if path != dest:
            shutil.copy2(path, dest)
        self._current_image_name = filename
        self._refresh_image_preview()

    def _remove_image(self) -> None:
        self._current_image_name = None
        self._refresh_image_preview()

    def _refresh_image_preview(self) -> None:
        if self._current_image_name:
            image_name = os.path.basename(self._current_image_name.replace('\\', '/'))
            img_path = os.path.join(_RESOURCES, 'materials', image_name)
            if os.path.exists(img_path):
                try:
                    img = Image.open(img_path).resize((100, 100), Image.LANCZOS)
                    self._preview_photo = ImageTk.PhotoImage(img)
                    self._img_label.config(image=self._preview_photo)
                    return
                except Exception:
                    pass
        placeholder = self._get_placeholder()
        if placeholder:
            self._img_label.config(image=placeholder)





    def _filter_supplier_dropdown(self, _event: tk.Event) -> None:
        query = self._add_sup_var.get().lower()
        filtered = [n for n in self._all_supplier_names if query in n.lower()]
        self._add_sup_cb['values'] = filtered

    def _add_supplier(self) -> None:
        name = self._add_sup_var.get().strip()
        if not name:
            messagebox.showwarning('Поставщик не выбран', 'Выберите поставщика из списка.',
                                    parent=self)
            return
        supplier = self._all_supplier_map.get(name)
        if not supplier:
            messagebox.showerror('Ошибка', 'Поставщик не найден в базе данных.', parent=self)
            return

        if any(r['id'] == supplier.id for r in self._supplier_rows):
            messagebox.showinfo('Уже добавлен', 'Данный поставщик уже в списке.', parent=self)
            return
        self._supplier_rows.append({'id': supplier.id, 'name': supplier.name})
        self._sup_tree.insert('', 'end', iid=str(supplier.id),
                               values=(supplier.name, supplier.supplier_type or '',
                                       supplier.inn or ''))
        self._add_sup_var.set('')

    def _remove_supplier(self) -> None:
        selected = self._sup_tree.selection()
        if not selected:
            messagebox.showwarning('Не выбрано', 'Выберите поставщика для удаления.', parent=self)
            return
        for iid in selected:
            sup_id = int(iid)
            self._supplier_rows = [r for r in self._supplier_rows if r['id'] != sup_id]
            self._sup_tree.delete(iid)





    def _update_purchase_info(self, *_) -> None:
        try:
            qty = int(self._qty_var.get() or '0')
            min_qty = int(self._min_qty_var.get() or '0')
            pkg_qty = int(self._pkg_qty_var.get() or '1')
            price = float(self._price_var.get() or '0')
        except ValueError:
            self._purchase_label.config(text='—')
            return

        if qty >= min_qty or pkg_qty <= 0:
            self._purchase_label.config(text='Закупка не требуется.')
            return

        import math
        deficit = min_qty - qty
        packages = math.ceil(deficit / pkg_qty)
        total_units = packages * pkg_qty
        total_cost = total_units * price

        text = (
            f'Дефицит: {deficit} ед.\n'
            f'Кратность упаковки: {pkg_qty} ед./уп.\n'
            f'Необходимо закупить: {packages} упак. ({total_units} ед.)\n'
            f'Сумма закупки: {total_cost:,.2f} руб.'
        )
        self._purchase_label.config(text=text)





    def _validate(self) -> Optional[dict]:
        errors = []

        title = self._title_var.get().strip()
        if not title:
            errors.append('• Наименование не может быть пустым.')

        type_name = self._type_var.get().strip()
        if not type_name:
            errors.append('• Необходимо выбрать тип материала.')

        qty_str = self._qty_var.get().strip()
        if not qty_str.lstrip('-').isdigit():
            errors.append('• Количество на складе должно быть целым числом.')
        else:
            qty = int(qty_str)

        min_qty_str = self._min_qty_var.get().strip()
        if not min_qty_str.isdigit():
            errors.append('• Минимальное количество должно быть неотрицательным целым числом.')
        else:
            min_qty = int(min_qty_str)
            if min_qty < 0:
                errors.append('• Минимальное количество не может быть отрицательным.')

        pkg_str = self._pkg_qty_var.get().strip()
        if not pkg_str.isdigit() or int(pkg_str) < 1:
            errors.append('• Количество в упаковке должно быть натуральным числом (≥ 1).')

        price_str = self._price_var.get().strip().replace(',', '.')
        try:
            price = float(price_str)
            if price < 0:
                errors.append('• Стоимость не может быть отрицательной.')
        except ValueError:
            errors.append('• Стоимость должна быть числом (допускаются сотые части).')

        if errors:
            messagebox.showerror(
                'Ошибка ввода',
                'Пожалуйста, исправьте следующие ошибки:\n\n' + '\n'.join(errors),
                parent=self,
            )
            return None

        type_id = self._db.get_or_create_material_type(type_name)

        return {
            'title':            title,
            'material_type_id': type_id,
            'image':            self._current_image_name,
            'price':            float(price_str),
            'quantity':         int(qty_str),
            'min_quantity':     int(min_qty_str),
            'package_quantity': int(pkg_str),
            'unit':             self._unit_var.get().strip(),
            'description':      self._desc_text.get('1.0', 'end').strip() or None,
        }

    def _save(self) -> None:
        data = self._validate()
        if data is None:
            return

        try:
            if self._is_new:
                mat_id = self._db.add_material(data)
            else:
                mat_id = self._material_id
                self._db.update_material(mat_id, data)


            if not self._is_new:
                old_suppliers = self._db.get_suppliers_for_material(mat_id)
                for s in old_suppliers:
                    self._db.remove_supplier_from_material(mat_id, s.id)

            for row in self._supplier_rows:
                self._db.add_supplier_to_material(mat_id, row['id'])

        except Exception as exc:
            messagebox.showerror('Ошибка сохранения',
                                  f'Не удалось сохранить материал:\n{exc}', parent=self)
            return

        self._parent.refresh()
        self._on_close()

    def _delete(self) -> None:
        if not messagebox.askyesno(
            'Подтверждение удаления',
            f'Вы уверены, что хотите удалить материал?\nЭто действие нельзя отменить.',
            parent=self,
        ):
            return

        try:
            self._db.delete_material(self._material_id)
        except Exception as exc:
            messagebox.showerror('Ошибка', f'Не удалось удалить материал:\n{exc}', parent=self)
            return

        self._parent.refresh()
        self._on_close()





    def _on_close(self) -> None:
        if self._mousewheel_bound:
            self.unbind_all('<MouseWheel>')
            self._mousewheel_bound = False
        self._parent.edit_window_open = False
        self.destroy()
