from tkinter import *
from datetime import date, datetime, timedelta
import sqlite3
from pathlib import Path

# Пути к базе данных и логотипу рядом с программой
folder = Path(__file__).resolve().parent
DB = folder / 'events.db'

months = ['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
          'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь']
days = ['понедельник', 'вторник', 'среда', 'четверг',
        'пятница', 'суббота', 'воскресенье']


def create_db():
    con = sqlite3.connect(DB)
    # Проверяем, создаётся ли таблица впервые
    exists = con.execute("SELECT name FROM sqlite_master "
                         "WHERE type='table' AND name='events'").fetchone()
    con.execute('CREATE TABLE IF NOT EXISTS events ('
                'id INTEGER PRIMARY KEY, date TEXT NOT NULL, '
                'name TEXT NOT NULL)')
    if exists is None:
        today = date.today()
        # Примеры событий для проверки трёх вариантов срока
        examples = [(today - timedelta(days=1), 'Пример: встреча'),
                    (today, 'Пример: занятие'),
                    (today + timedelta(days=1), 'Пример: консультация')]
        for d, name in examples:
            con.execute('INSERT INTO events (date, name) VALUES (?, ?)',
                        (d.isoformat(), name))
    con.commit()
    con.close()


def add_event(name, event_date):
    con = sqlite3.connect(DB)
    con.execute('INSERT INTO events (date, name) VALUES (?, ?)',
                (event_date.isoformat(), name))
    con.commit()
    con.close()


def get_events(year, month):
    con = sqlite3.connect(DB)
    # Например, 2026-11-% — все даты ноября 2026 года
    pattern = f'{year:04d}-{month:02d}-%'
    result = con.execute('SELECT date, name FROM events '
                         'WHERE date LIKE ? ORDER BY date, id',
                         (pattern,)).fetchall()
    con.close()
    return result


def event_text(event_date, name, today):
    # weekday() возвращает номер дня недели от 0 до 6
    difference = (event_date - today).days
    if difference > 0:
        status = f'Осталось дней: {difference}'
    elif difference < 0:
        status = f'Прошло дней: {-difference}'
    else:
        status = 'Сегодня'
    return (f'{name}\n{event_date:%d.%m.%Y}, '
            f'{days[event_date.weekday()]} — {status}\n\n')


def main():
    create_db()
    root = Tk()
    root.title('Календарь событий')
    root.geometry('440x320')

    def add_window():
        win = Toplevel(root)
        win.title('Добавить событие')
        win.geometry('420x250')
        win.focus_set()

        Label(win, text='Новое событие', font=('Arial', 16)).grid(
            row=0, column=0, columnspan=2, pady=15)
        Label(win, text='Название:').grid(row=1, column=0, padx=10, pady=8)
        name_entry = Entry(win, width=28)
        name_entry.grid(row=1, column=1, padx=10)
        Label(win, text='Дата (ДД.ММ.ГГГГ):').grid(
            row=2, column=0, padx=10, pady=8)
        date_entry = Entry(win, width=28)
        date_entry.grid(row=2, column=1, padx=10)
        date_entry.insert(0, date.today().strftime('%d.%m.%Y'))
        info = Label(win, text='', wraplength=390)
        info.grid(row=4, column=0, columnspan=2, pady=10)

        def save():
            name = name_entry.get().strip()
            if not name:
                info['text'] = 'Введите название события.'
                return
            try:
                d = datetime.strptime(date_entry.get().strip(), '%d.%m.%Y').date()
            except ValueError:
                info['text'] = 'Введите правильную дату: ДД.ММ.ГГГГ.'
                return
            add_event(name, d)
            info['text'] = 'Событие добавлено в календарь.'
            name_entry.delete(0, END)

        Button(win, text='Сохранить', command=save).grid(
            row=3, column=0, padx=10, pady=10)
        Button(win, text='Назад', command=win.destroy).grid(
            row=3, column=1, pady=10)
        name_entry.focus_set()

    def view_window():
        win = Toplevel(root)
        win.title('Просмотр событий')
        win.geometry('780x480')
        win.minsize(650, 430)
        win.focus_set()
        today = date.today()

        # Четыре фрейма, как в условии ДЗ
        top = Frame(win, bd=2, relief=GROOVE)
        left = Frame(win, bd=2, relief=GROOVE)
        right = Frame(win, bd=2, relief=GROOVE)
        bottom = Frame(win, bd=2, relief=GROOVE)

        top.grid(row=0, column=0, columnspan=2, sticky=EW, padx=8, pady=8)
        left.grid(row=1, column=0, sticky=NS, padx=8, pady=4)
        right.grid(row=1, column=1, sticky=NSEW, padx=8, pady=4)
        bottom.grid(row=2, column=0, columnspan=2, sticky=EW, padx=8, pady=8)
        win.grid_columnconfigure(1, weight=1)
        win.grid_rowconfigure(1, weight=1)

        # Верхняя часть — текущая дата и день недели
        current = Label(top, text=f'Текущая дата: {today:%d.%m.%Y}, '
                                  f'{days[today.weekday()]}', font=('Arial', 13))
        current.pack(pady=8)

        # Левая часть — год и список месяцев
        Label(left, text='Введите год:').pack(pady=5)
        year_entry = Entry(left, width=15)
        year_entry.pack(padx=10)
        year_entry.insert(0, str(today.year))
        Label(left, text='Выберите месяц:').pack(pady=5)
        month_list = Listbox(left, selectmode=SINGLE, height=12,
                             width=16, exportselection=0)
        for month in months:
            month_list.insert(END, month)
        month_list.pack(padx=10, pady=5)
        month_list.selection_set(today.month - 1)

        # Правая часть — информация о событиях
        Label(right, text='События месяца', font=('Arial', 13)).pack(pady=5)
        scroll = Scrollbar(right)
        scroll.pack(side=RIGHT, fill=Y)
        output = Text(right, width=49, height=16, wrap=WORD,
                      yscrollcommand=scroll.set)
        output.pack(fill=BOTH, expand=True, padx=6, pady=6)
        scroll.config(command=output.yview)
        output.config(state=DISABLED)

        def show():
            today = date.today()
            current['text'] = f'Текущая дата: {today:%d.%m.%Y}, {days[today.weekday()]}'
            output.config(state=NORMAL)
            output.delete(1.0, END)
            try:
                year = int(year_entry.get())
                if not 1 <= year <= 9999:
                    raise ValueError
            except ValueError:
                output.insert(END, 'Введите корректный год (от 1 до 9999).')
                output.config(state=DISABLED)
                return
            selected = month_list.curselection()
            if not selected:
                output.insert(END, 'Выберите месяц.')
                output.config(state=DISABLED)
                return
            month = selected[0] + 1
            events = get_events(year, month)
            if not events:
                output.insert(END, 'В этом месяце событий нет.')
            else:
                for d, name in events:
                    event_date = date.fromisoformat(d)
                    output.insert(END, event_text(event_date, name, today))
            output.config(state=DISABLED)

        # Нижняя часть — кнопки из задания
        Button(bottom, text='Просмотр', width=15, command=show).pack(
            side=LEFT, padx=15, pady=8)
        Button(bottom, text='Назад', width=15, command=win.destroy).pack(
            side=RIGHT, padx=15, pady=8)

    Label(root, text='Календарь событий', font=('Arial', 19, 'bold')).pack(pady=12)
    # Сохраняем ссылку на картинку, чтобы Tkinter её не удалил
    root.logo = PhotoImage(file=str(folder / 'logo.gif'))
    Label(root, image=root.logo).pack(pady=5)
    Button(root, text='Добавить событие', width=23, command=add_window).pack(pady=8)
    Button(root, text='Просмотр событий', width=23, command=view_window).pack(pady=8)
    root.mainloop()


if __name__ == '__main__':
    main()
