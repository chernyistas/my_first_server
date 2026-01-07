from http.server import HTTPServer, BaseHTTPRequestHandler
import os
from urllib.parse import unquote


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
STATIC_DIR = os.path.join(BASE_DIR, 'static')

def read_template(template_name):
    """Читает HTML шаблон из папки templates"""
    template_path = os.path.join(TEMPLATES_DIR, template_name)

    try:
        with open(template_path, 'r', encoding='utf-8') as file:
            return file.read()
    except FileNotFoundError:
        return None

def read_static_file(relative_path):
    """Читает статический файл из папки static"""
    file_path = os.path.join(STATIC_DIR, relative_path)
    try:
        with open(file_path, 'rb') as file:
            return file.read()
    except FileNotFoundError:
        return None

def render_template(template_content, context=None):
    """Заменяет плейсхолдеры {{key}} в шаблоне на значения из context"""
    if context is None:
        context = {}

    result = template_content
    for key, value in context.items():
        placeholder = f"{{{{{key}}}}}"
        result = result.replace(placeholder, str(value))

    return result



class OurHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        # Статические файлы
        if self.path.startswith('/static/'):
            self.handle_static_file()
            return

        # Favicon - отдаем пустой ответ если файла нет
        if self.path == '/favicon.ico':
            self.send_response(204)  # No Content
            self.end_headers()
            return

        # Маршрутизация
        if self.path == '/':
            template_content = read_template('index.html')
            if template_content:
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(template_content.encode('utf-8'))
            else:
                self.send_error(500, "Template not found")

        elif self.path == '/about':
           template_content = read_template('about.html')
           if template_content:
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(template_content.encode('utf-8'))
           else:
               self.send_error(500, "Template not found")

        else:
            self.send_error(404, "Page not found")

    def do_POST(self):
        if self.path == '/submit':
            # Читаем данные формы
            content_length = int(self.headers.get('Content-Length', 0))
            post_data_bytes = self.rfile.read(content_length)
            post_data = post_data_bytes.decode('utf-8')

            # Разбираем данные
            parsed_data = {}
            for pair in post_data.split('&'):
                if '=' in pair:
                    key, value = pair.split('=', 1)
                    parsed_data[unquote(key)] = unquote(value)

            # Рендерим шаблон
            template_content = read_template('thanks.html')
            if template_content:
                # Создаем контекст для подстановки
                context = {
                    'username': parsed_data.get('username', 'Аноним'),
                    'message': parsed_data.get('message', 'Пустое сообщение')
                }
                rendered_content = render_template(template_content, context)

                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(rendered_content.encode('utf-8'))
            else:
                self.send_error(500, "Template not found")
        else:
            self.send_error(404, "Page not found")

    def handle_static_file(self):
        """Обрабатывает запросы к статическим файлам"""
        # Убираем /static/ из пути
        relative_path = self.path[len('/static/'):]

        # Безопасность: проверяем, что путь не содержит ..
        if '..' in relative_path:
            self.send_error(403, "Path traversal attempt detected")
            return

        relative_path = os.path.normpath(relative_path).lstrip(os.sep)

        # Добавляем проверку на пустой путь
        if not relative_path:
            self.send_error(404, "Directory listing not allowed")
            return


        file_content = read_static_file(relative_path)
        if file_content is None:
            self.send_error(404, "File not found")
            return

        content_type = self.get_content_type(relative_path)
        self.send_response(200)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(file_content)))
        self.end_headers()
        self.wfile.write(file_content)


    def get_content_type(self, filename):
        """Определяет Content-Type по расширению файла"""
        if filename.endswith('.css'):
            return 'text/css'
        elif filename.endswith('.js'):
            return 'application/javascript'
        elif filename.endswith('.html'):
            return 'text/html'
        elif filename.endswith('.png'):
            return 'image/png'
        elif filename.endswith('.jpg') or filename.endswith('.jpeg'):
            return 'image/jpeg'
        elif filename.endswith('.gif'):
            return 'image/gif'
        elif filename.endswith('.svg'):
            return 'image/svg+xml'
        elif filename.endswith('.ico'):
            return 'image/x-icon'
        elif filename.endswith('.txt'):
            return 'text/plain'
        else:
            return 'application/octet-stream'

    def log_message(self, format, *args):
        pass



if __name__ == "__main__":
    server_address = ('', 8000)
    httpd = HTTPServer(server_address, OurHandler)
    print("🚀 Сервер запущен на http://localhost:8000")
    print("📁 Статические файлы: /static/")
    print("📄 Шаблоны: /templates/")
    print("⏹️  Ctrl+C для остановки")
    print("-" * 50)
    httpd.serve_forever()