import sys
import json
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QGridLayout,QLineEdit, QPushButton, QTextEdit, QMessageBox, QListWidget, QListWidgetItem, QListView)
from PyQt5.QtCore import Qt , QStringListModel 
from PyQt5.QtGui import QFont,QClipboard 
from mega import Mega
class copy_botton(QPushButton):
    def __init__(self, namex):
        super().__init__()
        self.namex = namex
        self.clicked.connect(self.copy_selection_data)
    def copy_selection_data(self):  
        clipboard = QApplication.clipboard()
        clipboard.setText(self.namex)
        
class MegaDownloader(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle('MEGA JSON Explorer')
        self.setGeometry(300, 300, 400, 500)
        
        self.layout = QVBoxLayout()

        # --- Campo: Correo ---
        self.input_email = QLineEdit()
        self.input_email.setText("sorrinoka@gmail.com")       
        self.layout.addWidget(self.input_email)
        
        # Layout horizontal para la contraseña y el botón de ojo
        self.pass_layout = QHBoxLayout()
        
        self.input_pass = QLineEdit()
        self.input_pass.setEchoMode(QLineEdit.Password) # Por defecto oculto
        self.input_pass.setText("contraseñamega")       
        self.pass_layout.addWidget(self.input_pass)

        self.btn_toggle = QPushButton('👁') # Podrías usar un ícono o texto
        self.btn_toggle.setFixedWidth(40)
        self.btn_toggle.setCheckable(True)
        self.btn_toggle.toggled.connect(self.toggle_password_visibility)
        self.pass_layout.addWidget(self.btn_toggle)
        
        self.layout.addLayout(self.pass_layout)

        # --- Botón de acción ---
        self.btn_descargar = QPushButton('Conectar y Analizar')
        self.btn_descargar.clicked.connect(self.procesar_mega)
        self.btn_descargar.setStyleSheet("background-color: #d9534f; color: white; padding: 10px;")
        self.layout.addWidget(self.btn_descargar)

        # --- Salida ---
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.layout.addWidget(self.output_text)
           
        self.setLayout(self.layout)

    def toggle_password_visibility(self, checked):
        """ Cambia entre modo Password y modo Normal """
        if checked:
            self.input_pass.setEchoMode(QLineEdit.Normal)
            self.btn_toggle.setText('🔒') # Ícono cuando se muestra
        else:
            self.input_pass.setEchoMode(QLineEdit.Password)
            self.btn_toggle.setText('👁') # Ícono cuando se oculta
    def mode_items_select(self):
        self.view_layout = QGridLayout()
        self.lista_items = QListView()
        modelo = QStringListModel(self.lista_keys)       
        self.lista_items.setModel(modelo)       
        self.btn_view = QPushButton("View") 
        self.btn_remove = QPushButton("Remove") 
        self.btn_new_item = QPushButton("New") 
        self.btn_edit_select = QPushButton("Edit") 
        self.view_layout.addWidget(self.lista_items, 0,0,1,2)
        self.view_layout.addWidget(self.btn_remove,1,0)
        self.view_layout.addWidget(self.btn_view,2,0)
        self.view_layout.addWidget(self.btn_new_item,1,1)
        self.view_layout.addWidget(self.btn_edit_select,2,1)
                 
        self.layout.addLayout(self.view_layout)
        self.btn_view.clicked.connect(self.view_data_item)
        self.btn_new_item.clicked.connect(self.crear_new_item)
        self.btn_edit_select.clicked.connect(self.edit_select_item)
        self.btn_remove.clicked.connect(self.delete_item)
        self.view_item_layout= None
        self.edit_item_layout= None
    def delete_item(self):
        indexes = self.lista_items.selectionModel().selectedIndexes()
        if indexes:
            # 2. Tomamos el primer (y único) índice
            index = indexes[0]
            # 3. EXTRAEMOS el dato ANTES de borrar la fila
            nombre_item = index.data(Qt.ItemDataRole.DisplayRole)
            # 4. Ahora sí, eliminamos del modelo
            self.lista_items.model().removeRow(index.row())
            del self.data[nombre_item]
            self.output_text.clear()
            self.actualizar_mega()
        else : 
            QMessageBox.information(self, "aviso", "seleccionar item")
    def hide_layout_widgets(self,layout,mode):
        for i in range(layout.count()):
            item = layout.itemAt(i)
            widget = item.widget()
            if widget is not None:
                if mode == 1 :
                    widget.hide()
                else : 
                    widget.show()
    def actualizar_mega(self):
        # 1. Verificar si tenemos la sesión iniciada (el objeto 'm' del login)
        # Necesitarías guardar 'm' como 'self.m' durante el login
        if not hasattr(self, 'm'):
            self.output_text.append("❌ Error: No hay sesión activa.")
            return

        try:
            self.output_text.append("\n🔄 Iniciando actualización en MEGA...")
            
            # 2. Guardar self.data (tu JSON actualizado) en un archivo temporal
            nombre_archivo = 'dataOnline.json'
            ruta_temporal = os.path.join(os.getcwd(), nombre_archivo)
            
            with open(ruta_temporal, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=4) # Guardamos con formato bonito

            # 3. Buscar si ya existe el archivo en MEGA para borrarlo (opcional, para no duplicar)
            archivo_viejo = self.m.find(nombre_archivo)
            if archivo_viejo:
                self.output_text.append("🗑️ Eliminando versión antigua en la nube...")
                self.m.destroy(archivo_viejo[0]) # Borra el archivo anterior

            # 4. Subir el nuevo archivo
            self.output_text.append("📤 Subiendo nueva versión...")
            self.m.upload(ruta_temporal)
            
            self.output_text.append("✅ ¡MEGA actualizado con éxito!")

            # 5. Limpiar el archivo temporal local
            if os.path.exists(ruta_temporal):
                os.remove(ruta_temporal)

        except Exception as e:
            QMessageBox.information(self, "error" ,f"fallo al actualizar : {str(e)}")
            
                
    def crear_new_item(self):
        self.hide_layout_widgets(self.view_layout, 1)
        self.edit_item_layout = QGridLayout()
        list_keys = ["item", "link", "nombre","apellido","clave","email"]
        self.list_input_values = []
        idx = 0
        for i in list_keys:
            input_widget = QLineEdit()
            self.edit_item_layout.addWidget(QLabel(f"{i} :"),idx,0)
            self.edit_item_layout.addWidget(input_widget,idx,1)
            self.list_input_values.append(input_widget)
            idx = idx + 1
        btn_crear_new_item = QPushButton("Crear")
        btn_crear_new_item.clicked.connect(self.add_new_item)
        self.edit_item_layout.addWidget(btn_crear_new_item,6,0)
        self.pass_layout.addLayout(self.edit_item_layout)
    def add_new_item(self):
        list_keys = ["item", "link", "nombre","apellido","clave","email"]
        idx = 0
        name_key=self.list_input_values[0].text()
        if name_key not in self.data:
            self.data[name_key] = []  # inicializa la lista
            for i in self.list_input_values:        
                if idx > 0:
                    self.data[name_key].append({list_keys[idx]:i.text()}) 
                idx = idx + 1
            lista_actual = self.lista_items.model().stringList()                
            lista_actual.append(name_key)
            self.lista_items.model().setStringList(lista_actual)
            #actualizar_mega
            self.output_text.clear()
            self.actualizar_mega()
            self.context = "crear_new_item" 
            self.back_mode()
        else : 
            QMessageBox.information(self, "aviso", "ya existe un item con el nombre {name_key}")
            
            
    def edit_select_item(self):        
        indexes = self.lista_items.selectionModel().selectedIndexes()
        if indexes : 
            self.hide_layout_widgets(self.view_layout, 1)
            self.update_item_layout = QGridLayout()
            list_keys = ["link", "nombre","apellido","clave","email"]
            self.input_update_item = []
            list_values = []
            idx = indexes[0]
            index = self.lista_items.model().data(idx , Qt.DisplayRole) 
            self.current_sel_item = index
            idx = 0
            for key in self.data.keys():
                if key == index :
                    po = self.data[key]
                    for i in po : 
                        sd =i.keys()
                        for x in sd:
                            list_values.append(i[x])
                    break
                                    
            for i in list_keys:
                input_item = QLineEdit()
                input_item.setText(list_values[idx])
                self.input_update_item.append(input_item)
                self.update_item_layout.addWidget(QLabel(f"{i} :"),idx,0)
                btn_item = copy_botton(list_values[idx])
                btn_item.setFixedWidth(20)
                self.update_item_layout.addWidget(input_item,idx,1)
                self.update_item_layout.addWidget(btn_item,idx,2)
                idx = idx + 1
            back = QPushButton("back")
            btn_update = QPushButton("update")
            self.context = "edit_items"
            back.clicked.connect(self.back_mode)
            btn_update.clicked.connect(self.update_data_mega)
            self.update_item_layout.addWidget(back,6,0) 
            self.update_item_layout.addWidget(btn_update,6,1) 
            self.pass_layout.addLayout(self.update_item_layout)
        else :
            QMessageBox.information(self, "Seleccion", "falta seleccionar")
 
    def update_data_mega(self):
        list_keys = ["link", "nombre","apellido","clave","email"]
        idx = 0
        for i in self.input_update_item:        
            self.data[self.current_sel_item][idx]={list_keys[idx] : i.text()} 
            idx = idx + 1
        #actualizar_mega
        self.output_text.clear()
        self.actualizar_mega()
        self.context = "edit_item" 
        self.back_mode()
            
    def view_data_item(self):        
        indexes = self.lista_items.selectionModel().selectedIndexes()
        if indexes : 
            self.hide_layout_widgets(self.view_layout, 1)
            self.view_item_layout = QGridLayout()
            list_keys = ["item", "link", "nombre","apellido","clave","email"]
            list_values = []
            idx = indexes[0]
            index = self.lista_items.model().data(idx , Qt.DisplayRole) 
            list_values.append(index)
            idx = 0
            for key in self.data.keys():
                if key == index :
                    po = self.data[key]
                    for i in po : 
                        sd =i.keys()
                        for x in sd:
                            list_values.append(i[x])
                    break
                            
            for i in list_keys:
                if idx == 4:
                    clave = list_values[idx]
                    oculto = "*"*len(clave)
                    label_item = QLabel(oculto)
                else :
                    label_item = QLabel(list_values[idx])
                self.view_item_layout.addWidget(QLabel(f"{i} :"),idx,0)
                btn_item = copy_botton(list_values[idx])
                btn_item.setFixedWidth(20)
                self.view_item_layout.addWidget(label_item,idx,1)
                self.view_item_layout.addWidget(btn_item,idx,2)
                idx = idx + 1
            back = QPushButton("back")
            self.context = "lista_items"
            back.clicked.connect(self.back_mode)
            self.view_item_layout.addWidget(back,6,0) 
            self.pass_layout.addLayout(self.view_item_layout)
        else :
            QMessageBox.information(self, "Seleccion", "falta seleccionar")
 
    def back_mode(self):
        if self.context == "lista_items":
            self.hide_layout_widgets(self.view_item_layout, 1)
            self.hide_layout_widgets(self.view_layout, 2)
        if self.context == "close_save_data":
            self.hide_layout_widgets(self.view_layout,1)
            if self.edit_item_layout :
                self.hide_layout_widgets(self.edit_item_layout,1)
            if self.view_item_layout :
                self.hide_layout_widgets(self.view_item_layout,1)
            self.output_text.show()
        if self.context == "crear_new_item":
            self.hide_layout_widgets(self.edit_item_layout , 1) 
            self.hide_layout_widgets(self.view_layout, 2)
        if self.context == "edit_item":
            self.hide_layout_widgets(self.update_item_layout , 1) 
            self.hide_layout_widgets(self.view_layout, 2)
    def procesar_mega(self):
        # ... (mismo código de lógica de MEGA que antes)
        email = self.input_email.text()
        password = self.input_pass.text()
        
        if not email or not password:
            QMessageBox.warning(self, 'Error', 'Faltan credenciales')
            return

        self.output_text.append("Iniciando sesión...")
        QApplication.processEvents()
        try:
            mega = Mega()
            # Intento de login
            self.m = mega.login(email, password)
            self.output_text.append("✅ Sesión iniciada correctamente.")
            
            # Búsqueda automática de dataOnline.json
            self.output_text.append("🔍 Buscando 'dataOnline.json'...")
            QApplication.processEvents()
            
            archivo = self.m.find('dataOnline.json')

            if archivo:
                self.output_text.append("📥 Archivo encontrado. Descargando contenido...")
                QApplication.processEvents()
                
                # Descarga temporal
                ruta_descargada = self.m.download(archivo)
                # Leer y parsear JSON
                with open(ruta_descargada, "r", encoding="utf-8") as f:
                    try:
                        self.data = json.load(f)
                        self.lista_keys= []
                        if isinstance(self.data, dict):
                            for key in self.data.keys():
                                self.lista_keys.append(f"{key}")
                            
                            self.output_text.hide()
                            self.btn_toggle.hide() 
                            self.btn_descargar.hide()
                            self.input_pass.hide()
                            self.input_email.hide()
                            self.mode_items_select()
                        else:
                            self.output_text.append("⚠️ El archivo no es un objeto JSON válido (diccionario).")
                            
                    except json.JSONDecodeError:
                        self.output_text.append("❌ Error: El archivo no tiene un formato JSON válido.")

                # Limpieza
                if os.path.exists(ruta_descargada):
                    os.remove(ruta_descargada)
            else:
                self.output_text.append("⚠️ No se encontró 'dataOnline.json' en la raíz de MEGA.")       # (Lógica de MEGA omitida aquí por brevedad, es la misma del paso anterior)
        except Exception as e:
            error_msg = str(e)
            if "Error 1" in error_msg:
                self.output_text.append("❌ Error 1: Credenciales incorrectas o fallo en la API.")
            else:
                self.output_text.append(f"❌ Error crítico: {error_msg}")               

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setFont(QFont("Arial", 18))   
    ex = MegaDownloader()
    ex.show()
    sys.exit(app.exec_())
