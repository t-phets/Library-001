# 📚 Smart Library Management CLI

ระบบจัดการคลังหนังสือและยืม-คืนผ่าน Terminal ขนาดพกพา ที่มาพร้อมกับระบบรายงานผลลัพธ์แบบสแกนสายตาง่าย (Scannable Report) มีระบบความปลอดภัยของข้อมูลด้วยลูกเล่น **Immutability (Frozen Dataclass)** และการคัดกรองข้อมูลขาเข้าด้วย **Structural Pattern Matching** ของ Python

---

## 🚀 ฟีเจอร์เด่น (Key Features)

* **Type Safe & Pattern Matching:** รองรับการกรองข้อมูลขาเข้าหลากหลายรูปแบบ (String, Tuple, List, หรือ Book Object) และคัดกรองข้อมูลที่ผิดพลาดออกให้อัตโนมัติด้วย Python Structural Pattern Matching
* **Immutable Book Data:** ใช้ `@dataclass(frozen=True)` เพื่อป้องกันไม่ให้ข้อมูลหนังสือถูกแก้ไขโดยไม่ตั้งใจระหว่างการรันระบบ 
* **Bulletproof State Management:** ระบบตรวจสอบสถานะอัจฉริยะ ป้องกันการยืมหนังสือที่ถูกยืมไปแล้ว หรือการคืนหนังสือที่ไม่ได้ถูกยืม
* **Rich Terminal UI:** แสดงผล Log และ Catalog ของระบบอย่างสวยงาม สบายตา ผ่าน `rich` library

---

## 📦 การติดตั้ง (Installation)

โปรเจกต์นี้ต้องการเพียงคลังไลบรารีภายนอกชิ้นเดียวคือ `my-ask-lib` (ซึ่งจะติดตั้ง `rich` เข้ามาให้พร้อมใช้งาน) 

```bash
pip install my-ask-lib
```

---

## 🛠️ โครงสร้างคลาสภายในระบบ (Architecture)

เพื่อให้เข้าใจการทำงานร่วมกันของคลาสต่าง ๆ ภายในระบบ:

| คลาส (Class) | หน้าที่และความรับผิดชอบ (Responsibility) |
| :--- | :--- |
| `Book` | พิมพ์เขียวเก็บข้อมูลหนังสือ (`title`, `author`, `_is_borrowed`) เป็น Object แบบคงที่แก้ไขไม่ได้ |
| `Outcome` | `Enum` ที่รวบรวมสถานะและประเภทของผลลัพธ์ทั้งหมด พร้อมกำหนดว่าเป็นประเภทแจ้งเตือน (Warning) หรือไม่ |
| `Report` | ตัวรวบรวมและจัดหมวดหมู่ผลลัพธ์ที่เกิดขึ้นจากคำสั่งยืม คืน หรือเพิ่มหนังสือ |
| `LibraryNotifier` | ตัวจัดการพิมพ์รายงาน (Log) และแสดงคลังหนังสืออกทางหน้าจอผ่าน `rich` console |
| `Library` | หัวใจหลักของระบบ ทำหน้าที่คุมคลังข้อมูลหนังสือ และประมวลผลธุรกรรม (Transactions) |

---

## 💡 ตัวอย่างการใช้งาน (Quick Start Example)

ด้านล่างนี้คือตัวอย่างการนำไปเขียนใช้งานจริงในไฟล์โปรเจกต์ของคุณ:

```python
from my_library import Library, LibraryNotifier, Book

# 1. เริ่มต้นสร้างห้องสมุด
lib = Library()

# 2. เพิ่มหนังสือเข้าคลัง (รองรับข้อมูลหลายรูปแบบ)
add_report = lib.add_books(
    "Harry Potter",
    ("Dune", "Frank Herbert"),
    Book(title="1984", author="George Orwell"),
    ("Foundation",),               # Tuple 1 สมาชิก
    ["The Hobbit", "Neuromancer"],  # ส่งเป็น List
    "Harry Potter",                 # ลองใส่ซ้ำ (Duplicate)
    12345                           # ข้อมูลผิดประเภท (Invalid)
)
LibraryNotifier.announce("Add Books Stage", add_report)

# 3. ทำรายการยืมหนังสือ
borrow_report = lib.borrow_books("Harry Potter", "Dune", "Neuromancer")
LibraryNotifier.announce("Borrow Stage", borrow_report)

# 4. ทดสอบระบบป้องกันข้อผิดพลาด (Edge Cases)
# ยืมซ้ำ
double_borrow = lib.borrow_books("Harry Potter")
LibraryNotifier.announce("Double Borrow Check", double_borrow)

# คืนหนังสือ
return_report = lib.return_books(["Dune", "1984", "Non-Existing-Book"])
LibraryNotifier.announce("Return Stage", return_report)

# 5. แสดงรายชื่อหนังสือทั้งหมดในระบบ ณ ปัจจุบัน
LibraryNotifier.show_catalog(lib.all_books.values())
```

---

## 🔒 ข้อมูลเพิ่มเติมด้านความปลอดภัย (Data Safety Note)

> ⚠️ **หมายเหตุเรื่องการอัปเดตสถานะ:** เนื่องจากคลาส `Book` ถูกล็อกไว้ให้ไม่สามารถแก้ไขค่าได้โดยตรง (`frozen=True`) การเปลี่ยนสถานะการยืม-คืนในระบบจะใช้วิธีสร้าง Object หนังสือตัวใหม่ผ่านฟังก์ชัน `replace()` และสลับสับเปลี่ยนเข้าไปแทนที่ใน Dictionary ของคลังหนังสือหลักทันที ทำให้มั่นใจได้ว่าประวัติข้อมูลจะไม่เกิดการทับซ้อนหรือสูญหายระหว่างการประมวลผลคอนเคอเรนซีเบื้องต้น