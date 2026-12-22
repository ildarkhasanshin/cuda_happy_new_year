import os
from datetime import datetime
from cudatext import *
import locale
import random
import textwrap

from cudax_lib import get_translation
_ = get_translation(__file__)

class Command:
    fn_config = None
    only_in_december = 1
    wrap_width = 25
    tree = None
    title = 'HappyNewYear!'

    def on_start2(self, ed_self):
        self.fn_config = os.path.join(app_path(APP_DIR_SETTINGS), 'cuda_happy_new_year.ini')
        self.wrap_width = self.get_wrap_width()
        self.only_in_december = self.get_only_in_december()
        if not self.only_in_december:
            self.init_panel()
        else:
            if self.is_december():
                self.init_panel()

    def get_only_in_december(self):
        only_in_december = ini_read(self.fn_config, 'options', 'only_in_december', '-')
        if (only_in_december == '-'):
            ini_write(self.fn_config, 'options', 'only_in_december', str(self.only_in_december))
        if only_in_december == '-' or only_in_december == '1':
            return True
        else:
            return False

    def get_wrap_width(self):
        wrap_width = ini_read(self.fn_config, 'options', 'wrap_width', '-')
        if (wrap_width == '-'):
            ini_write(self.fn_config, 'options', 'wrap_width', str(self.wrap_width))
            wrap_width = self.wrap_width

        return wrap_width

    def print_wrapped(self, text):
        res = []
        for line in textwrap.wrap(text, width=int(self.wrap_width), break_long_words=False):
            res.append(line)

        return res

    def get_random_line(self):
        fn = 'ru.txt' if 'ru' in locale.getlocale()[0] else 'en.txt'
        path = os.path.dirname(os.path.abspath(__file__)) + os.sep + 'data' + os.sep + fn
        if os.path.isfile(path):
            with open(path, 'r', encoding = 'utf-8') as file:
                lines = file.readlines()
            if not lines:
                return None

            return self.print_wrapped(random.choice(lines).rstrip('\n'))
        else:
            print(f'error: file "{fn}" not found')

    def get_days(self):
        return '{}'.format((datetime(int(datetime.now().strftime('%Y')) + 1, 1, 1) - datetime.today()).days)

    def get_msg(self):
        return self.print_wrapped(_('There are left until the New Year (days)') + ': ' + self.get_days())

    def is_december(self):
        return int(datetime.now().strftime('%m')) == 12

    def init_panel(self):
        self.h_dlg = dlg_proc(0, DLG_CREATE)

        dlg_proc(self.h_dlg, DLG_PROP_SET, prop={
            'on_show': self.update
        })

        n = dlg_proc(self.h_dlg, DLG_CTL_ADD, prop='treeview')
        dlg_proc(self.h_dlg, DLG_CTL_PROP_SET, index=n, prop={
            'name': 'tree',
            'a_r': ('',']'),
            'a_b': ('',']'),
            'on_focus_enter': self.update,
            'on_focus_exit': self.update,
            'on_select': self.update,
        })

        self.tree = dlg_proc(self.h_dlg, DLG_CTL_HANDLE, index=n)
        tree_proc(self.tree, TREE_PROP_SHOW_ROOT, text='0')

        dlg_proc(self.h_dlg, DLG_SCALE)
        tree_proc(self.tree, TREE_THEME)

        app_proc(PROC_SIDEPANEL_ADD_DIALOG, (
            self.title,
            self.h_dlg,
            os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img', 'hny.png')
        ))

        self.set_sidebar_btn_txt(self.get_days())
        self.set_tree_text()

    def update(self, id_dlg, id_ctl, data='', info=''):
        cur_days = button_proc(self.get_sidebar_btn_h(), BTN_GET_OVERLAY)
        get_days = self.get_days()
        if (cur_days != get_days):
            self.set_sidebar_btn_txt(self.get_days())
            self.remove_tree()
            self.set_tree_text()

    def get_sidebar_btn_h(self):
        btn_h_ = ''
        for item in app_proc(PROC_SIDEPANEL_ENUM_ALL, ''):
            if item['cap'] == self.title:
                btn_h_ = item['btn_h']

        return btn_h_

    def set_sidebar_btn_txt(self, txt):
        button_proc(self.get_sidebar_btn_h(), BTN_SET_OVERLAY, txt)

    def set_tree_text(self):
        self.h_ = []
        res1 = self.get_msg()
        if res1:
            k = 0
            h0 = 0
            for i in res1:
                h_ = tree_proc(self.tree, TREE_ITEM_ADD, index=-1, text=i)
                if k == 0:
                    h0 = h_
                self.h_.append(h_)
            h_ = tree_proc(self.tree, TREE_ITEM_ADD, index=-1, text='* * *')
            self.h_.append(h_)
        res2 = self.get_random_line()
        if res2:
            for i in res2:
                h_ = tree_proc(self.tree, TREE_ITEM_ADD, index=-1, text=i)
                self.h_.append(h_)
        tree_proc(self.tree, TREE_ITEM_SELECT, h0)

    def remove_tree(self):
        for h__ in self.h_:
            tree_proc(self.tree, TREE_ITEM_DELETE, h__)

    def config(self):
        file_open(self.fn_config)
