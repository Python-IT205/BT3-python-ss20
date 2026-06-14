import logging
import traceback

# 1. Cấu hình hệ thống Logging ra file tournament_app.log
logging.basicConfig(
    filename="tournament_app.log",
    level=logging.INFO,
    format="[%Y-%m-%d %H:%M:%S,%f] - [%(levelname)s] - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding="utf-8"
)

# 2. Dữ liệu ban đầu của giải đấu
matches = [
    {
        "match_id": "M01",
        "team_a": "T1",
        "team_b": "GenG",
        "score_a": 2,
        "score_b": 1,
        "status": "Completed"
    },
    {
        "match_id": "M02",
        "team_a": "JDG",
        "team_b": "BLG",
        "score_a": 0,
        "score_b": 0,
        "status": "Pending"
    }
]


def determine_winner(match: dict) -> str:
    """
    Hàm phụ trợ xác định đội chiến thắng dựa trên trạng thái và điểm số.
    
    :param match: Dictionary chứa thông tin chi tiết của một trận đấu.
    :return: Tên đội thắng, 'Draw' (Hòa), hoặc 'Not Started' (Chưa diễn ra).
    """
    try:
        if match["status"] == "Pending":
            return "Not Started"
        
        score_a = match["score_a"]
        score_b = match["score_b"]
        
        if score_a > score_b:
            return match["team_a"]
        elif score_b > score_a:
            return match["team_b"]
        else:
            return "Draw"
    except KeyError as e:
        logging.error(f"Missing expected key in match data: {e}")
        return "Data Error"


def display_matches(match_list: list):
    """Hiển thị toàn bộ lịch thi đấu và kết quả dạng cột chuẩn hóa."""
    if not match_list:
        print("Hiện chưa có trận đấu nào trong hệ thống.")
        return

    print("\n--- LỊCH THI ĐẤU & KẾT QUẢ ---")
    print(f"{'Mã trận':<10} | {'Đội A':<15} | {'Đội B':<15} | {'Tỷ số':<7} | Trạng thái")
    print("-" * 70)
    
    for match in match_list:
        try:
            m_id = match["match_id"]
            t_a = match["team_a"]
            t_b = match["team_b"]
            s_a = match["score_a"]
            s_b = match["score_b"]
            status = match["status"]
            print(f"{m_id:<10} | {t_a:<15} | {t_b:<15} | {s_a}-{s_b:<5} | {status}")
        except KeyError as e:
            print(f"Lỗi: Bản ghi trận đấu thiếu trường thông tin dữ liệu ({e})")
            logging.error(f"KeyError inside display_matches: {e}")
            
    logging.info("User viewed the match list.")


def add_match(match_list: list):
    """Thêm một trận đấu mới vào hệ thống với các bẫy dữ liệu đầu vào."""
    print("\n--- THÊM TRẬN ĐẤU MỚI ---")
    match_id = input("Nhập mã trận đấu: ").strip()
    if not match_id:
        print("Mã trận đấu không được để trống.")
        logging.warning("User tried to add a match with empty match ID.")
        return

    # Kiểm tra trùng mã trận đấu
    if any(m["match_id"] == match_id for m in match_list):
        print(f"Lỗi: Mã trận đấu {match_id} đã tồn tại.")
        logging.warning(f"Match ID {match_id} already exists.")
        return

    team_a = input("Nhập tên Đội A: ").strip()
    team_b = input("Nhập tên Đội B: ").strip()
    if not team_a or not team_b:
        print("Tên đội không được để trống.")
        logging.warning("User tried to add a match with empty team name.")
        return

    new_match = {
        "match_id": match_id,
        "team_a": team_a,
        "team_b": team_b,
        "score_a": 0,
        "score_b": 0,
        "status": "Pending"
    }
    match_list.append(new_match)
    print(f"Thành công: Đã thêm trận đấu {match_id}.")
    logging.info(f"Match {match_id} added successfully")


def get_valid_score(prompt_message: str) -> int:
    """Hàm phụ trợ ép người dùng nhập đúng số nguyên lớn hơn hoặc bằng 0."""
    while True:
        try:
            score_input = input(prompt_message).strip()
            score = int(score_input)
            if score < 0:
                print("Điểm số phải lớn hơn hoặc bằng 0.")
                logging.error(f"Negative score input detected: {score}")
                continue
            return score
        except ValueError as e:
            print("Điểm số phải là số nguyên. Vui lòng nhập lại.")
            logging.error(f"Invalid score input. Error: {e}")


def update_score(match_list: list):
    """Cập nhật tỷ số trận đấu và bẫy lỗi nhập liệu dữ liệu ẩn."""
    print("\n--- CẬP NHẬT TỶ SỐ TRẬN ĐẤU ---")
    match_id = input("Nhập mã trận đấu cần cập nhật: ").strip()
    
    target_match = next((m for m in match_list if m["match_id"] == match_id), None)
    if not target_match:
        print(f"Không tìm thấy trận đấu mang mã {match_id}.")
        logging.warning(f"User tried to update non-existing match {match_id}")
        return

    print(f"\nTrận đấu: {target_match['team_a']} vs {target_match['team_b']} ({target_match['status']})")
    score_a = get_valid_score("Nhập điểm Đội A: ")
    score_b = get_valid_score("Nhập điểm Đội B: ")

    # Giải quyết Edge Case: Bẫy ẩn tỷ số 0-0 cần trọng tài xác nhận
    if score_a == 0 and score_b == 0:
        confirm = input("Tỷ số đang là 0-0. Trọng tài có xác nhận trận đã hoàn thành không? (y/n): ").strip().lower()
        if confirm == 'y':
            target_match["status"] = "Completed"
        else:
            target_match["status"] = "Pending"
    else:
        target_match["status"] = "Completed"

    target_match["score_a"] = score_a
    target_match["score_b"] = score_b
    
    print(f"Thành công: Đã cập nhật tỷ số trận đấu {match_id}.")
    logging.info(f"Match {match_id} score updated successfully")


def generate_report(match_list: list):
    """Xuất báo cáo thống kê các trận đấu đã hoàn thành kèm theo kết quả chung cuộc."""
    print("\n--- BÁO CÁO THỐNG KÊ GIẢI ĐẤU ---")
    completed_matches = [m for m in match_list if m.get("status") == "Completed"]

    if not completed_matches:
        print("Chưa có trận đấu nào hoàn thành.")
        print("Tổng số trận đã hoàn thành: 0")
        return

    for match in completed_matches:
        winner = determine_winner(match)
        result_text = f"Kết quả: {winner}" if winner != "Draw" else "Kết quả: Hòa (Draw)"
        print(f"{match['match_id']}: {match['team_a']} {match['score_a']}-{match['score_b']} {match['team_b']} | {result_text}")
        
    print(f"\nTổng số trận đã hoàn thành: {len(completed_matches)}")
    logging.info("User generated tournament report.")


def main():
    """Hàm khởi chạy vòng lặp menu chính của hệ thống."""
    while True:
        print("\n===== HỆ THỐNG QUẢN LÝ GIẢI ĐẤU RIKKEI ESPORTS =====")
        print("1. Hiển thị lịch thi đấu & Kết quả")
        print("2. Thêm trận đấu mới")
        print("3. Cập nhật tỷ số trận đấu")
        print("4. Báo cáo thống kê")
        print("5. Thoát chương trình")
        print("==================================================")
        
        choice = input("Chọn chức năng (1-5): ").strip()
        
        if choice == "1":
            display_matches(matches)
        elif choice == "2":
            add_match(matches)
        elif choice == "3":
            update_score(matches)
        elif choice == "4":
            generate_report(matches)
        elif choice == "5":
            print("Đang đóng hệ thống... Tạm biệt!")
            logging.info("System shutdown smoothly.")
            break
        else:
            print("Lựa chọn không hợp lệ! Vui lòng chọn từ 1 đến 5.")
            logging.warning(f"Invalid menu choice selected: '{choice}'")


if __name__ == "__main__":
    main()
    
    import unittest
# Import hàm cần test từ file main.py
from main import determine_winner

class TestTournamentLogic(unittest.TestCase):

    def test_team_a_wins(self):
        """Kiểm tra trường hợp Đội A chiến thắng (score_a > score_b)"""
        match_data = {
            "match_id": "M01",
            "team_a": "T1",
            "team_b": "GenG",
            "score_a": 2,
            "score_b": 0,
            "status": "Completed"
        }
        self.assertEqual(determine_winner(match_data), "T1")

    def test_match_draw(self):
        """Kiểm tra trường hợp hai đội hòa nhau (score_a == score_b)"""
        match_data = {
            "match_id": "M02",
            "team_a": "JDG",
            "team_b": "BLG",
            "score_a": 1,
            "score_b": 1,
            "status": "Completed"
        }
        self.assertEqual(determine_winner(match_data), "Draw")

    def test_match_pending(self):
        """Kiểm tra trận đấu chưa diễn ra (status == 'Pending')"""
        match_data = {
            "match_id": "M03",
            "team_a": "G2",
            "team_b": "FNC",
            "score_a": 0,
            "score_b": 0,
            "status": "Pending"
        }
        self.assertEqual(determine_winner(match_data), "Not Started")

if __name__ == "__main__":
    unittest.main()