import psycopg2
from psycopg2 import sql
import tkinter as tk
from tkinter import ttk, messagebox

class DatabaseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Database Tourfirm App")
        self.connection = None

        # Список таблиц
        self.tables = ["added_service", "client", "contact_info", "contract", "document",
               "doc_type", "hotel", "hotel_list", "manager_list", "manager", "payment",
               "service_list", "service_type", "tour", "tour_list", "type_tour"]
        # Подключение к базе данных
        try:
            self.connection = psycopg2.connect(
                dbname="Assigm_Db",
                user="postgres",
                password="root",
                host="localhost",
                port=5432
            )
            messagebox.showinfo("Успех", "Соединение с базой данных установлено.")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка подключения к базе данных: {e}")

        # Интерфейс
        self.create_widgets()

    def create_widgets(self):
        # Фреймы
        self.frame_controls = tk.Frame(self.root)
        self.frame_controls.pack(fill=tk.X, padx=10, pady=5)

        self.frame_table = tk.Frame(self.root)
        self.frame_table.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Элементы управления
        tk.Label(self.frame_controls, text="Выберите таблицу:").pack(side=tk.LEFT, padx=5)

        self.table_name_var = tk.StringVar()
        self.table_selector = ttk.Combobox(
            self.frame_controls, textvariable=self.table_name_var, values=self.tables, state="readonly"
        )
        self.table_selector.pack(side=tk.LEFT, padx=5)
        self.table_selector.current(0)  # Установить первую таблицу по умолчанию

        self.view_button = tk.Button(self.frame_controls, text="Просмотр", command=self.view_table)
        self.view_button.pack(side=tk.LEFT, padx=5)

        self.add_button = tk.Button(self.frame_controls, text="Добавить запись", command=self.add_row_window)
        self.add_button.pack(side=tk.LEFT, padx=5)

        self.delete_button = tk.Button(self.frame_controls, text="Удалить запись", command=self.delete_row)
        self.delete_button.pack(side=tk.LEFT, padx=5)

        # Таблица (Treeview)
        self.table = ttk.Treeview(self.frame_table, columns=(), show="headings", selectmode='browse')
        self.table.pack(fill=tk.BOTH, expand=True)

        self.edit_button = tk.Button(self.frame_controls, text="Редактировать запись", command=self.edit_row)
        self.edit_button.pack(side=tk.LEFT, padx=5)

        tk.Button(self.root, text="Запросы", command=self.open_queries_window).pack(pady=10)

        self.table.bind("<ButtonRelease-1>", self.on_row_select)  # Обработчик выбора строки

    def open_queries_window(self):
        QueryWindow(self.root, self.connection)

    def view_table(self):
        table_name = self.table_name_var.get().strip()
        if not table_name:
            messagebox.showerror("Ошибка", "Выберите таблицу.")
            return

        try:
            with self.connection.cursor() as cursor:
                # Начало транзакции
                cursor.execute("BEGIN;")
                # if table_name == 'client':
                #     # query = sql.SQL("SELECT id_client, name, surname, DOB, passport, phone_number, email FROM {table} INNER JOIN contact_info ON client.id_contact_info = contact_info.id_contact_info").format(table=sql.Identifier(table_name))
                #     query = sql.SQL("SELECT id_client, name, surname, DOB, passport, id_contact_info FROM {table}").format(table=sql.Identifier(table_name))
                #     cursor.execute(query) 
                    
                # elif table_name == 'contract':
                #     # query = sql.SQL("SELECT id_contract, DOC, contract.id_client, client.surname, payment_type, payment_status, contract.id_doc, document.name FROM {table} \
                #     #                 INNER JOIN client ON client.id_client = contract.id_client \
                #     #                 INNER JOIN payment ON payment.id_payment = contract.id_contract \
                #     #                 INNER JOIN document ON document.id_doc = contract.id_doc").format(table=sql.Identifier(table_name))
                #     query = sql.SQL("SELECT id_contract, DOC, contract.id_client, id_payment, contract.id_doc FROM {table}").format(table=sql.Identifier(table_name))
                #     cursor.execute(query)
                    
                # elif table_name == 'tour':
                #     query = sql.SQL("SELECT id_tour, name, country, city, DOS, DOF, cost, id_type_tour FROM {table}").format(table=sql.Identifier(table_name))
                #     cursor.execute(query) 
                    
                # elif table_name == 'hotel':
                #     query = sql.SQL("SELECT id_hotel, name, rating, address, URL, id_contact_info FROM {table}").format(table=sql.Identifier(table_name))
                #     cursor.execute(query) 
                    
                # elif table_name == 'manager':
                #     # query = sql.SQL("SELECT id_manager, name, surname, official_salary, phone_number, email FROM {table} INNER JOIN contact_info ON manager.id_contact_info = contact_info.id_contact_info").format(table=sql.Identifier(table_name))
                #     query = sql.SQL("SELECT id_manager, name, surname, official_salary, id_contact_info FROM {table}").format(table=sql.Identifier(table_name))
                #     cursor.execute(query) 
                    
                # elif table_name == 'document':
                #     query = sql.SQL("SELECT id_document, DOI, id_doc_type, name FROM {table}").format(table=sql.Identifier(table_name))
                #     cursor.execute(query) 
                    
                # elif table_name == 'added_service':
                #     # query = sql.SQL("SELECT id_service, name, cost, service_type FROM {table} INNER JOIN service_type ON service_type.id_service_type = added_service.id_service_type").format(table=sql.Identifier(table_name))
                #     query = sql.SQL("SELECT id_service, name, cost, id_service_type FROM {table}").format(table=sql.Identifier(table_name))
                #     cursor.execute(query) 
             
                query = sql.SQL("SELECT * FROM {table}").format(table=sql.Identifier(table_name))
                cursor.execute(query)
                
                rows = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]

                # Очистка предыдущих данных
                self.table.delete(*self.table.get_children())
                self.table["columns"] = columns

                for col in columns:
                    self.table.heading(col, text=col)
                    self.table.column(col, width=100, anchor=tk.CENTER)

                for row in rows:
                    self.table.insert("", tk.END, values=row)

                # Завершение транзакции
                cursor.execute("COMMIT;")

        except Exception as e:
            # Откат транзакции в случае ошибки
            try:
                with self.connection.cursor() as cursor:
                    cursor.execute("ROLLBACK;")
            except:
                pass  # Если ошибка произошла при откате, игнорируем её

            messagebox.showerror("Ошибка", f"Ошибка при просмотре таблицы: {e}")

    def add_row_window(self):
        AddRowWindow(self.root, self.connection, self.table_name_var.get())

    def delete_row(self):
        # Получение ID выбранной строки
        selected_item = self.table.selection()
        if not selected_item:
            messagebox.showerror("Ошибка", "Выберите строку для удаления.")
            return

        item_values = self.table.item(selected_item)["values"]
        table_name = self.table_name_var.get().strip()

       
        if table_name == "client":
            column_name = "id_client"
            id_value = item_values[0]  # IDclient
            
        elif table_name == "contract":
            column_name = "id_contract"
            id_value = item_values[0] # ID contract
            
        elif table_name == "tour":
            column_name = "id_tour"
            id_value = item_values[2]  # ID tour
            
        # elif table_name == "tour_type":
        #     column_name = "id_tour_type"
        #     id_value = item_values[2]  # ID tour_type
              
        elif table_name == "hotel":
            column_name = "id_hotel"
            id_value = item_values[0] # ID hotel
            
        elif table_name == "manager":
            column_name = "id_manager"
            id_value = item_values[0] # ID manager
            
        elif table_name == "contact_info":
            column_name = "id_contact_info"
            id_value = item_values[0] # ID contact_info
            
        elif table_name == "document":
            column_name = "id_document"
            id_value = item_values[0] # ID document
            
        # elif table_name == "doc_type":
        #     column_name = "id_doc_type"
        #     id_value = item_values[0] # ID doc_type
            
        elif table_name == "added_service":
            column_name = "id_added_service"
            id_value = item_values[0] # ID added_service
            
        # elif table_name == "service_type":
        #     column_name = "id_service_type"
        #     id_value = item_values[0] # ID service_type
            
        elif table_name == "payment":
            column_name = "id_payment"
            id_value = item_values[0] # ID payment
        else:
            messagebox.showerror("Ошибка", "Таблица не поддерживает удаление по ID.")
            return

        try:
            with self.connection.cursor() as cursor:
                # Начало транзакции
                cursor.execute("BEGIN;")

                query = sql.SQL("DELETE FROM {table} WHERE {column} = %s").format(
                    table=sql.Identifier(table_name),
                    column=sql.Identifier(column_name)
                )
                cursor.execute(query, (id_value,))
                self.connection.commit()

                # Завершение транзакции
                cursor.execute("COMMIT;")
                self.connection.commit()

                messagebox.showinfo("Успех", f"Запись с {column_name} = {id_value} удалена.")
                self.view_table()  # Обновляем таблицу после удаления

        except Exception as e:
            # Откат транзакции в случае ошибки
            try:
                with self.connection.cursor() as cursor:
                    cursor.execute("ROLLBACK;")
            except:
                pass  # Если ошибка произошла при откате, игнорируем её

            messagebox.showerror("Ошибка", f"Ошибка при удалении записи: {e}")

    def edit_row(self):
        # Получение ID выбранной строки
        selected_item = self.table.selection()
        if not selected_item:
            messagebox.showerror("Ошибка", "Выберите строку для редактирования.")
            return

        item_values = self.table.item(selected_item)["values"]
        columns = self.table["columns"]
        table_name = self.table_name_var.get().strip()

        # Создание окна для редактирования
        EditRowWindow(self.root, self.connection, table_name, columns, item_values)

    def on_row_select(self, event):
        selected_item = self.table.selection()
        if selected_item:
            self.delete_button.config(state=tk.NORMAL)  # Разрешаем удаление после выбора строки
            self.edit_button.config(state=tk.NORMAL)  # Разрешаем редактирование после выбора строки
        else:
            self.delete_button.config(state=tk.DISABLED)  # Отключаем кнопку удаления, если строка не выбрана
            self.edit_button.config(state=tk.DISABLED)  # Отключаем кнопку редактирования, если строка не выбрана
            
class AddRowWindow:
    def __init__(self, parent, connection, table_name):
        self.parent = parent
        self.connection = connection
        self.table_name = table_name

        # Создание окна для добавления записи
        self.add_window = tk.Toplevel(parent)
        self.add_window.title(f"Добавить запись в таблицу {table_name}")
        self.add_window.geometry("400x300")

        self.entries = {}

        self.create_widgets()

    def create_widgets(self):
        # Создание полей для ввода значений
        frame = tk.Frame(self.add_window)
        frame.pack(padx=10, pady=10)

        try:
            with self.connection.cursor() as cursor:
                cursor.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = '{self.table_name}'")
                columns = [row[0] for row in cursor.fetchall()]

            for i, column in enumerate(columns):
                label = tk.Label(frame, text=column)
                label.grid(row=i, column=0, padx=5, pady=5, sticky="w")

                entry = tk.Entry(frame)
                entry.grid(row=i, column=1, padx=5, pady=5, sticky="w")
                self.entries[column] = entry

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при загрузке структуры таблицы: {e}")
            self.add_window.destroy()
            return

        # Кнопка для добавления записи
        add_button = tk.Button(self.add_window, text="Добавить", command=self.add_record)
        add_button.pack(pady=10)
    

        
    def add_record(self):
        values = {col: entry.get() for col, entry in self.entries.items()}

        try:
            with self.connection.cursor() as cursor:
                columns = ', '.join(values.keys())
                placeholders = ', '.join(['%s'] * len(values))
                query = f"INSERT INTO {self.table_name} ({columns}) VALUES ({placeholders})"
                cursor.execute(query, list(values.values()))
                self.connection.commit()
                messagebox.showinfo("Успех", "Запись успешно добавлена.")
                self.add_window.destroy()
        except Exception as e:
            self.connection.rollback()
            messagebox.showerror("Ошибка", f"Ошибка при добавлении записи: {e}")
            
class EditRowWindow:
    def __init__(self, parent, connection, table_name, columns, row_data):
        self.parent = parent
        self.connection = connection
        self.table_name = table_name
        self.columns = columns
        self.row_data = row_data

        # Создание окна для редактирования
        self.edit_window = tk.Toplevel(parent)
        self.edit_window.title(f"Редактирование записи в таблице {table_name}")
        self.edit_window.geometry("400x300")
        self.entries = {}

        self.create_widgets()

    def create_widgets(self):
        # Фрейм для ввода данных
        frame = tk.Frame(self.edit_window)
        frame.pack(padx=10, pady=10)

        # Создаем поля ввода для всех столбцов строки
        for i, (col, value) in enumerate(zip(self.columns, self.row_data)):
            label = tk.Label(frame, text=col)
            label.grid(row=i, column=0, padx=5, pady=5, sticky="w")

            # Если столбец имеет ограниченный список значений (например, `Specialty`), используем выпадающий список
            if self.table_name == "payment" and col == "payment_status":
                dropdown_values = ['PAID', 'NOT PAID', 'HALF PAID']
                entry = ttk.Combobox(frame, values=dropdown_values, state="readonly")
                entry.set(value)  # Устанавливаем текущее значение
                
            if self.table_name == "payment" and col == "payment_type":
                dropdown_values = ['CASH', 'NON-CASH', 'MIXED']
                entry = ttk.Combobox(frame, values=dropdown_values, state="readonly")
                entry.set(value)  # Устанавливаем текущее значение
                
            elif self.table_name == "type_tour" and col == "type_tour":
                dropdown_values = ['beach-tour', 'ski-tour', 'excursion-tour', 'cruise-tour', 'wedding-tour', 'agro-tour']
                entry = ttk.Combobox(frame, values=dropdown_values, state="readonly")
                entry.set(value)  # Устанавливаем текущее значение  
            
            elif self.table_name == "doc_type" and col == "doc_type":
                dropdown_values = ['sertificat', 'Ticket', 'VISA']
                entry = ttk.Combobox(frame, values=dropdown_values, state="readonly")
                entry.set(value)  # Устанавливаем текущее значение 
            elif self.table_name == "service_type":
                dropdown_values = ['transfect', 'excursion', 'translator', 'transport']
                entry = ttk.Combobox(frame, values=dropdown_values, state="readonly")
                entry.set(value)  # Устанавливаем текущее значение 
            
            elif self.table_name == "hotel" and col == "rating":
                dropdown_values = ['one', 'two', 'three', 'four', 'five']
                entry = ttk.Combobox(frame, values=dropdown_values, state="readonly")
                entry.set(value)  # Устанавливаем текущее значение 
            else:
                entry = tk.Entry(frame)
                entry.insert(0, value)

            entry.grid(row=i, column=1, padx=5, pady=5, sticky="w")
            self.entries[col] = entry

        # Кнопка для сохранения изменений
        save_button = tk.Button(self.edit_window, text="Сохранить", command=self.save_changes)
        save_button.pack(pady=10)

    def save_changes(self):
        # Собираем обновленные значения
        updated_values = {col: entry.get() for col, entry in self.entries.items()}

        try:
            with self.connection.cursor() as cursor:
                # Начало транзакции
                cursor.execute("BEGIN;")

                # Генерация запроса `UPDATE`
                set_clause = ", ".join(f"{col} = %s" for col in self.columns)
                where_clause = f"{self.columns[0]} = %s"  # Первый столбец предполагается уникальным идентификатором

                query = sql.SQL("UPDATE {table} SET {set_clause} WHERE {where_clause}").format(
                    table=sql.Identifier(self.table_name),
                    set_clause=sql.SQL(set_clause),
                    where_clause=sql.SQL(where_clause)
                )

                # Выполнение запроса с параметрами
                cursor.execute(query, (*updated_values.values(), self.row_data[0]))
                self.connection.commit()

                # Завершение транзакции
                messagebox.showinfo("Успех", "Запись успешно обновлена.")
                self.edit_window.destroy()

        except Exception as e:
            # Откат транзакции при ошибке
            try:
                with self.connection.cursor() as cursor:
                    cursor.execute("ROLLBACK;")
            except:
                pass
            messagebox.showerror("Ошибка", f"Ошибка при обновлении записи: {e}")
            
class QueryWindow:
    def __init__(self, parent, connection):
        self.parent = parent
        self.connection = connection

        self.query_window = tk.Toplevel(parent)
        self.query_window.title("Запросы")
        self.query_window.geometry("600x400")

        self.create_widgets()

    def create_widgets(self):
        tk.Label(self.query_window, text="Выберите запрос", font=("Arial", 14)).pack(pady=10)

        # Кнопки для каждого запроса
        queries = [
            ("Учет заключенных договоров", self.query_contracts),
            ("Учет оплаченных договоров", self.query_paid_contracts),
            ("Учет выданных документов", self.query_show_documents),
            ("Учет дополнительных услуг по договору", self.query_added_services_by_contract),
            ("Учет клиентов, которые уезжают в заданный день", self.query_client_list_by_DOS),
            ("Получение информации об отелях по заданному туру", self.query_show_hotels),
            ("Изменение даты отправления по заданному договору", self.query_change_DOS_by_contract)
        ]

        for text, command in queries:
            tk.Button(self.query_window, text=text, command=command, width=50).pack(pady=5)

    # Запросы

    def query_contracts(self):
        self.execute_query(
            "SELECT * FROM contract",
            "Учет заключенных договоров"
        )

    def query_paid_contracts(self):
        self.execute_query(
            "SELECT DOC, contract.id_client, client.surname, payment_type, payment_status, contract.id_doc, document.name FROM contract\
                                    INNER JOIN client ON client.id_client = contract.id_client \
                                    INNER JOIN payment ON payment.id_payment = contract.id_contract \
                                    INNER JOIN document ON document.id_doc = contract.id_doc\
                                WHERE payment_status = 'PAID'",
            "Учет оплаченных договоров"
        )

    def query_show_documents(self):
        self.execute_query(
            "SELECT DOI, doc_type, name FROM document INNER JOIN doc_type ON document.id_doc_type = doc_type.id_doc_type",
            "Учет выданных документов"
        )

   

    def query_change_DOS_by_contract(self):
        # Создаем окно выбора
        query_window = tk.Toplevel()
        query_window.title("Изменение даты отправления по заданному договору")
        query_window.geometry("500x300")

        # Выпадающий список для выбора ID
        tk.Label(query_window, text="Выберите номер договора ID:").pack(pady=5)
        supplier_var = tk.StringVar()
        supplier_dropdown = ttk.Combobox(query_window, textvariable=supplier_var, state="readonly")
        supplier_dropdown.pack(pady=5)

        # Загрузка 
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT id_contract FROM contract")
                suppliers = cursor.fetchall()
                supplier_dropdown["values"] = [f"{s[0]}" for s in suppliers]
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при загрузке контрактов: {e}")
            query_window.destroy()
            return

        # Выпадающий список для выбора Tour
        tk.Label(query_window, text="Выберите тур:").pack(pady=5)
        material_var = tk.StringVar()
        material_dropdown = ttk.Combobox(query_window, textvariable=material_var, state="readonly")
        material_dropdown.pack(pady=5)

        # Обновление списка материалов при выборе поставщика
        def load_materials():
            selected_supplier = supplier_var.get()
            if not selected_supplier:
                return

            supplier_id = selected_supplier.split(" - ")[0].strip()
            try:
                with self.connection.cursor() as cursor:
                    query = """
                        SELECT DISTINCT tour.id_tour
                        FROM tour 
                        JOIN tour_list ON tour_list.id_tour =tour.id_tour
                        JOIN contract ON contract.id_contract = tour_list.id_contract
                        WHERE contract.id_contract = %s
                    """
                    cursor.execute(query, (supplier_id,))
                    materials = cursor.fetchall()
                    material_dropdown["values"] = [m[0] for m in materials]
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при загрузке ID туров: {e}")

        supplier_dropdown.bind("<<ComboboxSelected>>", lambda e: load_materials())

        # Поле ввода новой даты
        tk.Label(query_window, text="Введите новую дату:").pack(pady=5)
        new_cost_var = tk.StringVar()
        new_cost_entry = tk.Entry(query_window, textvariable=new_cost_var)
        new_cost_entry.pack(pady=5)

        # Кнопка для подтверждения изменений
        def update_cost():
            selected_supplier = supplier_var.get()
            selected_material = material_var.get()
            new_cost = new_cost_var.get()

            if not selected_supplier or not selected_material or not new_cost:
                messagebox.showerror("Ошибка", "Заполните все поля.")
                return

            supplier_id = selected_supplier.split(" - ")[0].strip()
            try:
                with self.connection.cursor() as cursor:
                
                    selected_material = str(selected_material)
                    new_cost = str(new_cost)
                    print(selected_material)
                    print(new_cost) 
                    query = """
                        UPDATE tour
                        SET DOS = %s
                        WHERE id_tour = %s
                    """
                    cursor.execute(query, (new_cost, selected_material))
                    self.connection.commit()
                    messagebox.showinfo("Успех", f"Дата отъезда '{selected_material}' обновлена.")
                    query_window.destroy()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при обновлении даты: {e}")

        tk.Button(query_window, text="Сохранить изменения", command=update_cost).pack(pady=10)

        # Кнопка для закрытия окна
        tk.Button(query_window, text="Закрыть", command=query_window.destroy).pack(pady=5)
   

    def query_added_services_by_contract(self):
        contract_id = self.get_input("Введите ID договора")
        if not contract_id:
            return

        self.execute_query(
            f"SELECT service_list.id_service, name, cost, service_type FROM service_list \
                INNER JOIN added_service ON service_list.id_service = added_service.id_service \
                INNER JOIN service_type ON service_type.id_service_type = added_service.id_service_type \
                WHERE service_list.id_contract = {contract_id}",
            f"Дополнительные услуги договора ID: {contract_id}"
        )

    def query_client_list_by_DOS(self):
        dos = self.get_input("Введите дату отъезда:")
        if not dos:
            return
       
        self.execute_query(
            f"SELECT client.name, client.surname, client.DOB, client.passport, contact_info.phone_number, contact_info.email FROM client \
                INNER JOIN contact_info ON contact_info.id_contact_info = client.id_contact_info \
                INNER JOIN contract ON contract.id_client = client.id_client \
                INNER JOIN tour_list ON tour_list.id_contract = contract.id_contract \
                INNER JOIN tour ON tour_list.id_tour = tour.id_tour \
                    WHERE tour.DOS = '{dos}'", 
            f"Учет клиентов, которые уезжают в заданный день: {dos}"
        )

    def query_show_hotels(self):
        tour_id = self.get_input("Введите ID тура:")
        if not tour_id:
            return
        self.execute_query(
            f"SELECT hotel.id_hotel, hotel.name, hotel.rating, hotel.address, hotel.URL, contact_info.phone_number, contact_info.email FROM hotel \
                INNER JOIN contact_info ON hotel.id_contact_info = contact_info.id_contact_info\
                INNER JOIN hotel_list ON hotel_list.id_hotel =  hotel.id_hotel\
                INNER JOIN tour ON tour.id_tour = hotel_list.id_tour\
                    WHERE tour.id_tour = '{tour_id}'",
            f"Информации об отелях по заданному туру: {tour_id}"
        )

    # Вспомогательные методы

    def execute_query(self, query, title):
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]

                self.display_results(title, columns, results)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при выполнении запроса: {e}")

    def display_results(self, title, columns, results):
        result_window = tk.Toplevel(self.query_window)
        result_window.title(title)

        tree = ttk.Treeview(result_window, columns=columns, show="headings")
        tree.pack(fill=tk.BOTH, expand=True)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)

        for row in results:
            tree.insert("", tk.END, values=row)

    def get_input(self, prompt):
        input_window = tk.Toplevel(self.query_window)
        input_window.title(prompt)

        tk.Label(input_window, text=prompt).pack(pady=10)

        entry = tk.Entry(input_window)
        entry.pack(pady=10)

        result = []

        def submit():
            result.append(entry.get())
            print(result)
            input_window.destroy()
        
        tk.Button(input_window, text="OK", command=submit).pack(pady=10)
        input_window.wait_window()

        return result[0] if result else None



if __name__ == "__main__":
    root = tk.Tk()  # Создание главного окна
    app = DatabaseApp(root)  # Инициализация приложения
    root.mainloop()  # Запуск цикла обработки событий Tkinter
