# Day 16 · Đề C · Chọn mẫu đa dạng trong ngân sách gán nhãn

So sánh hai cách chọn cùng số ảnh. Đo mức đa dạng và xem mỗi cách còn giữ được bao nhiêu mẫu khó. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề C. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Chốt `K` trong khoảng **15–25 ảnh** và dùng cùng kho cho cả hai cách. Đối chứng có thể chọn ngẫu nhiên hoặc chỉ chọn theo điểm tin cậy thấp.
- Điền `evidence/selected.csv`. Ghi `method=baseline` hoặc `method=proposed`, đánh `rank` từ 1 đến `K` cho mỗi cách. `verified=true` khi đã xác minh ảnh là mẫu khó, `false` khi đã kiểm và ảnh không khó. Dùng `scene_id=unknown` nếu chưa xác định được cảnh.
- Trong `evidence/pairs.csv`, cả `left_id` và `right_id` phải có trong `selected.csv` với cùng `method`. Ghi mỗi cặp một lần. Cùng cách lấy và kiểm cặp cho hai phương pháp. Nếu chỉ kiểm một phần, ghi số cặp đã kiểm của mỗi cách.
- Báo số nhóm cảnh, số cặp gần trùng trên số cặp đã kiểm và tỷ lệ mẫu khó. Hiển thị các ảnh đã chọn bằng tư liệu được phép chia sẻ. Dùng nhãn hoặc nhận xét độc lập để kiểm chứng độ đa dạng.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `image_url` | Link GitHub tới đúng tệp ảnh đã tải lên repo. `source_url` vẫn trỏ tới nguồn dữ liệu gốc. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "C",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "image",
    "baseline": {
      "name": "Chọn ngẫu nhiên",
      "seed": 16
    },
    "proposed": {
      "name": "Chọn từ nhiều cụm ảnh",
      "seed": 16
    },
    "split_rule": "Cả hai cách chọn từ cùng kho ứng viên.",
    "verification_rule": "Dùng nhãn xem lại bằng mắt để xác nhận cảnh và các mẫu khó.",
    "k": 15,
    "pair_review_rule": "Lấy cùng số cặp theo một quy tắc cho mỗi cách rồi kiểm bằng mắt.",
    "hard_sample_rule": "Mẫu khó có đối tượng mục tiêu bị che khuất một phần."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu trong kho; image_url trỏ tới tệp ảnh đã lưu trong repo.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id,image_url
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01,https://example.org/assets/img-01.jpg
```

Bảng `selected.csv` trích hai dòng đầu của mỗi cách. Với `K=15`, tiếp tục điền hạng 3 đến 15 cho mỗi cách, rồi thêm các cặp thực sự đã kiểm.

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference,scene_id
baseline,1,img-01,true,README.md,scene-01
baseline,2,img-02,false,README.md,scene-01
proposed,1,img-16,true,README.md,scene-08
proposed,2,img-17,false,README.md,scene-09
```

`evidence/pairs.csv`

```csv
method,left_id,right_id,near_duplicate,reference
baseline,img-01,img-02,true,README.md
proposed,img-16,img-17,false,README.md
```

Trong các dòng minh họa, cặp đối chứng gần trùng còn cặp đề xuất không gần trùng. Tính tỷ lệ mẫu khó và số nhóm cảnh sau khi điền đủ danh sách của hai cách.

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau.

### Vấn đề và nghiên cứu

[So sánh hai cách chọn 15 ảnh từ cùng kho ứng viên: đối chứng chọn ngẫu nhiên và đề xuất chọn theo sự phân tán qua cụm cảnh. Giả thuyết: cách đề xuất làm giảm cặp gần trùng và giữ nhiều cảnh hơn. Tài liệu tham khảo cần đọc khi hoàn tất: phần clustering và diversity sampling trong tài liệu scikit-learn (Cluster-based methods, https://scikit-learn.org/stable/modules/clustering.html) cùng quy tắc đánh giá bằng mắt của đề bài.]

### Dữ liệu và quyền sử dụng

[Đã thêm 240 ảnh từ train.zip vào images/train và ghi từng ảnh vào data_manifest.csv: 180 ảnh BDD100K và 60 ảnh Vietnam Traffic Sign Detection. Ảnh được sao chép nguyên trạng; manifest có SHA-256, nguồn, trạng thái quyền và image_url. Điều kiện giấy phép BDD100K và ghi nhận Public Domain của bộ biển báo được ghi trong DATA_LICENSES.md. Các tệp evidence/selected.csv và evidence/pairs.csv hiện vẫn là minh chứng demo, chưa được chọn/kiểm lại theo pool ảnh thật; bài vẫn ở trạng thái partial.]

### Cài đặt và chạy lại

[Không chạy notebook hoặc mô hình trong khung demo này. Cấu hình lặp lại là K=15, seed=16 cho cả hai cách, cùng pool kho-demo-C. Các CSV được lưu UTF-8; bước demo: (1) kiểm tra hai danh sách selected.csv có đúng 15 rank và cùng method; (2) kiểm tra mọi left_id/right_id thuộc cùng method trong selected.csv; (3) thay dữ liệu demo bằng dữ liệu thật rồi kiểm tra quyền và nhãn.]

### Đối chứng và kết quả

[Đối chứng là chọn ngẫu nhiên; đề xuất là chọn theo cụm cảnh. Điều kiện so sánh: cùng K=15, cùng pool và cùng seed. Minh chứng gồm evidence/selected.csv và evidence/pairs.csv. Chưa có kết quả thật vì cột verified đều false và các cặp/demo ở trạng thái minh họa. Khi kiểm tra thật, báo: số nhóm cảnh của mỗi cách và cặp gần trùng trên 5 cặp đã kiểm của mỗi cách, mẫu khó trên 15 mẫu của mỗi cách.]

### Phân tích lỗi và bước tiếp theo

[Giới hạn chính là dữ liệu demo không chứng minh độ đa dạng hay tỷ lệ mẫu khó. Ngoài ra, việc đánh dấu near_duplicate theo mẫu minh họa chưa thay cho kiểm bằng mắt. Tiếp theo, thu thập kho thật đã được cấp quyền, độc lập kiểm cảnh và mẫu khó, sau đó cập nhật verified, reference, near_duplicate và thay số liệu demo bằng tử số/mẫu số thực.]

### Demo và đóng góp

[Nhóm G04-T34: nộp khung repo đề C và hoàn tất cấu trúc CSV/JSON; bước demo tiếp theo là mở README, submission.json, selected.csv và pairs.csv để đối chiếu. Nội dung cần nộp thành viên cụ thể và lời giải thích ca sai nên được nhóm bổ sung trước khi khóa bài.]
