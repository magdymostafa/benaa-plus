from app import app

if __name__ == '__main__':
    # وضع debug=True يساعدنا في رؤية التعديلات فوراً دون إعادة تشغيل السيرفر
    app.run(debug=True)