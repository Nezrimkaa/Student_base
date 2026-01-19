from flask import Flask, request, jsonify, render_template_string
from bson.objectid import ObjectId
import pymongo

app = Flask(__name__)

import os

# Подключение к MongoDB
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://mongodb:27017/")
client = pymongo.MongoClient(MONGO_URI)
db = client["student_api"]
collection = db["students"]
# Реализация



@app.route("/api/students", methods=["GET"])
def get_students():
    students = []
    for s in collection.find():
        s["_id"] = str(s["_id"])  # Преобразуем ObjectId в строку
        students.append(s)
    return jsonify(students)




@app.route("/api/students/<id>", methods=["GET"])
def get_student(id):
    student = collection.find_one({"_id": ObjectId(id)})
    if student:
        student["_id"] = str(student["_id"])
        return jsonify(student)
    return jsonify({"error": "Студент не найден"}), 404




@app.route("/api/students", methods=["POST"])
def create_student():
    data = request.get_json()
    if not all(k in data for k in ("name", "city", "country")):
        return jsonify({"error": "Обязательные поля: name, city, country"}), 400
    student = {
        "name": data["name"],
        "city": data["city"],
        "country": data["country"],
        "skills": data.get("skills", []),
        "bio": data.get("bio", "")
    }
    result = collection.insert_one(student)
    student["_id"] = str(result.inserted_id)
    return jsonify(student), 201



@app.route("/api/students/<id>", methods=["PUT"])
def update_student(id):
    data = request.get_json()
    query = {"_id": ObjectId(id)}
    new_data = {"$set": data}
    result = collection.update_one(query, new_data)
    if result.matched_count:
        return jsonify({"message": "Студент обновлён"})
    return jsonify({"error": "Студент не найден"}), 404



@app.route("/api/students/<id>", methods=["DELETE"])
def delete_student(id):
    result = collection.delete_one({"_id": ObjectId(id)})
    if result.deleted_count:
        return jsonify({"message": "Студент удалён"})
    return jsonify({"error": "Студент не найден"}), 404


@app.route("/")
def index():
    html = """
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <title>Управление студентами</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            .form-group { margin-bottom: 15px; }
            label { display: block; margin-bottom: 5px; font-weight: bold; }
            input, textarea, button { padding: 8px; font-size: 14px; }
            button { background-color: #4CAF50; color: white; border: none; cursor: pointer; }
            button:hover { background-color: #45a049; }
            .student-card { border: 1px solid #ccc; padding: 15px; margin: 10px 0; border-radius: 5px; }
            .delete-btn { background-color: #f44336; }
            .delete-btn:hover { background-color: #d32f2f; }
            .update-btn { background-color: #2196F3; }
            .update-btn:hover { background-color: #0b7dda; }
        </style>
    </head>
    <body>
        <h1>Управление студентами</h1>

        <div class="form-group">
            <h2>Добавить нового студента</h2>
            <form id="addStudentForm">
                <div>
                    <label for="name">Имя:</label>
                    <input type="text" id="name" required>
                </div>
                <div>
                    <label for="city">Город:</label>
                    <input type="text" id="city" required>
                </div>
                <div>
                    <label for="country">Страна:</label>
                    <input type="text" id="country" required>
                </div>
                <div>
                    <label for="skills">Навыки (через запятую):</label>
                    <input type="text" id="skills">
                </div>
                <div>
                    <label for="bio">О себе:</label>
                    <textarea id="bio"></textarea>
                </div>
                <button type="submit">Добавить студента</button>
            </form>
        </div>

        <div id="studentsContainer">
            <h2>Список студентов</h2>
            <div id="studentsList"></div>
        </div>

        <script>
            // Загрузка списка студентов при загрузке страницы
            document.addEventListener('DOMContentLoaded', function() {
                loadStudents();
            });

            // Обработчик формы добавления студента
            document.getElementById('addStudentForm').addEventListener('submit', async function(e) {
                e.preventDefault();

                const studentData = {
                    name: document.getElementById('name').value,
                    city: document.getElementById('city').value,
                    country: document.getElementById('country').value,
                    skills: document.getElementById('skills').value.split(',').map(skill => skill.trim()).filter(skill => skill),
                    bio: document.getElementById('bio').value
                };

                try {
                    const response = await fetch('/api/students', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(studentData)
                    });

                    if (response.ok) {
                        document.getElementById('addStudentForm').reset();
                        loadStudents(); // Обновляем список
                    } else {
                        alert('Ошибка при добавлении студента');
                    }
                } catch (error) {
                    console.error('Ошибка:', error);
                    alert('Ошибка при добавлении студента');
                }
            });

            // Функция загрузки списка студентов
            async function loadStudents() {
                try {
                    const response = await fetch('/api/students');
                    const students = await response.json();

                    const studentsList = document.getElementById('studentsList');
                    studentsList.innerHTML = '';

                    students.forEach(student => {
                        const studentCard = document.createElement('div');
                        studentCard.className = 'student-card';
                        studentCard.innerHTML = `
                            <h3>${student.name}</h3>
                            <p><strong>ID:</strong> ${student._id}</p>
                            <p><strong>Город:</strong> ${student.city}</p>
                            <p><strong>Страна:</strong> ${student.country}</p>
                            <p><strong>Навыки:</strong> ${student.skills.join(', ') || 'Нет навыков'}</p>
                            <p><strong>О себе:</strong> ${student.bio || 'Не указано'}</p>
                            <button class="update-btn" onclick="updateStudent('${student._id}')">Обновить</button>
                            <button class="delete-btn" onclick="deleteStudent('${student._id}')">Удалить</button>
                        `;
                        studentsList.appendChild(studentCard);
                    });
                } catch (error) {
                    console.error('Ошибка при загрузке студентов:', error);
                }
            }

            // Функция удаления студента
            async function deleteStudent(id) {
                if (!confirm('Вы уверены, что хотите удалить этого студента?')) {
                    return;
                }

                try {
                    const response = await fetch(`/api/students/${id}`, {
                        method: 'DELETE'
                    });

                    if (response.ok) {
                        loadStudents(); // Обновляем список
                    } else {
                        alert('Ошибка при удалении студента');
                    }
                } catch (error) {
                    console.error('Ошибка:', error);
                    alert('Ошибка при удалении студента');
                }
            }

            // Функция обновления студента
            async function updateStudent(id) {
                // Получаем текущие данные студента
                try {
                    const response = await fetch(`/api/students/${id}`);
                    const student = await response.json();

                    // Создаем форму для обновления
                    const newName = prompt('Введите новое имя:', student.name) || student.name;
                    const newCity = prompt('Введите новый город:', student.city) || student.city;
                    const newCountry = prompt('Введите новую страну:', student.country) || student.country;
                    const newSkills = prompt('Введите новые навыки (через запятую):', student.skills.join(', ')) || student.skills.join(', ');
                    const newBio = prompt('Введите новую информацию о себе:', student.bio) || student.bio;

                    const updatedData = {
                        name: newName,
                        city: newCity,
                        country: newCountry,
                        skills: newSkills.split(',').map(skill => skill.trim()).filter(skill => skill),
                        bio: newBio
                    };

                    const updateResponse = await fetch(`/api/students/${id}`, {
                        method: 'PUT',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(updatedData)
                    });

                    if (updateResponse.ok) {
                        loadStudents(); // Обновляем список
                    } else {
                        alert('Ошибка при обновлении студента');
                    }
                } catch (error) {
                    console.error('Ошибка:', error);
                    alert('Ошибка при обновлении студента');
                }
            }
        </script>
    </body>
    </html>
    """
    return render_template_string(html)


if __name__ == "__main__":
    app.run(host='0.0.0.0', debug=True)