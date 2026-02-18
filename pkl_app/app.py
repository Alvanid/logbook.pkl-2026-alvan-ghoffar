from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

# ================= KONFIGURASI DATABASE =================
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///logbook.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ================= MODEL =================
class Logbook(db.Model):
    __tablename__ = "logbook"

    id = db.Column(db.Integer, primary_key=True)
    tanggal = db.Column(db.String(20), nullable=False)
    hari = db.Column(db.String(50), nullable=False)
    deskripsi = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default="Pending")


# ================= FUNCTION =================
def get_hari(tanggal):
    hari_list = [
        "Senin", "Selasa", "Rabu",
        "Kamis", "Jumat", "Sabtu", "Minggu"
    ]
    t = datetime.strptime(tanggal, "%Y-%m-%d")
    return hari_list[t.weekday()]


# ================= ROUTE =================

# HOME
@app.route("/")
def home():
    data = Logbook.query.order_by(Logbook.id.desc()).all()
    return render_template("base.html", details=data)


# TAMBAH
@app.route("/tambah", methods=["GET", "POST"])
def tambah():
    if request.method == "POST":

        tanggal = request.form.get("tanggal")
        deskripsi = request.form.get("deskripsi")

        if not tanggal or not deskripsi:
            flash("Tanggal dan deskripsi wajib diisi!", "danger")
            return redirect(url_for("tambah"))

        hari = get_hari(tanggal)

        log = Logbook(
            tanggal=tanggal,
            hari=hari,
            deskripsi=deskripsi,
            status="Pending"
        )

        db.session.add(log)
        db.session.commit()

        flash("Data berhasil disimpan!", "success")
        return redirect(url_for("home"))

    return render_template("tambah.html")


# HAPUS
@app.route("/hapus/<int:id>")
def hapus(id):
    log = Logbook.query.get_or_404(id)
    db.session.delete(log)
    db.session.commit()
    flash("Data berhasil dihapus!", "warning")
    return redirect(url_for("home"))


# APPROVE
@app.route("/approve/<int:id>")
def approve(id):
    log = Logbook.query.get_or_404(id)
    log.status = "Approved"
    db.session.commit()
    flash("Logbook di-approve!", "info")
    return redirect(url_for("home"))


# ================= RUN =================
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
