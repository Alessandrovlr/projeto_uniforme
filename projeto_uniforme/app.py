from flask import Flask, render_template, Response
from detector import detectar, pessoas_com_uniforme, pessoas_sem_uniforme

app = Flask(__name__)

def gen_frames():
    for frame in detectar():
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/')
def index():
    return render_template(
        'index.html',
        com_uniforme=pessoas_com_uniforme,
        sem_uniforme=pessoas_sem_uniforme
    )

@app.route('/dados')
def dados():
    return {
        "com_uniforme": pessoas_com_uniforme,
        "sem_uniforme": pessoas_sem_uniforme,
        "alerta": 1 if pessoas_sem_uniforme > 0 else 0
    }

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)
