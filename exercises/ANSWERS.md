# Bài làm Ngày 27 · FinOps

**Họ và tên** Ngô Duy Khánh

**Mã sinh viên** 2A202603870

## Bài 1 · Unit economics

1. Theo [kết quả bài 1](cost_ledger.txt), mỗi lần gọi Haiku tốn 0,0005 USD, bằng 1/20 mức 0,0100 USD của Sonnet. Tuy nhiên, chi phí trên mỗi ticket agent giải quyết được của B là 0,6486 USD, gấp **3,93 lần** mức 0,1652 USD của A. Trong 100 ticket, B tốn 0,20 USD gọi model, 0,20 USD cho công cụ và 45 USD chuyển 30 ca cho người xử lý. Khoản cuối chiếm 99,1% tổng chi phí.
2. Gọi x là chi phí mỗi lần chuyển cho người. Hai cấu hình hòa vốn khi (3,20 + 8x)/92 = (0,40 + 30x)/70, tức **x ≈ 0,08509 USD**. Trên mức này, A rẻ hơn.
3. Một lần thử lại làm tăng số request dù chưa giải quyết thêm ticket nào. B gọi 400 lần và giải quyết 70 ticket, còn A gọi 300 lần và giải quyết 92. Giá token cũng bỏ qua phí công cụ và nhân công. Vì vậy cần chia tổng chi phí của cả ca thành công lẫn thất bại cho số ca agent xử lý được.

## Bài 2 · Visibility & attribution

1. Trong [log prod được cung cấp](showback.md), **acme** đứng đầu với 0,1320 USD (40,8%), tiếp theo là lawfirm với 0,1160 USD. Chưa thể kết luận cho cả tháng. Khoản chưa rõ tenant là 0,0270 USD (8,3%), lớn hơn chênh lệch 0,0160 USD nên có thể đảo thứ hạng. Tỷ lệ thiếu tag bắt buộc là 5,8% vì tenant không thuộc ba tag bắt buộc.
2. Trước khi gọi model, gateway lấy user_id từ phiên xác thực hoặc tài khoản dịch vụ, feature từ bảng ánh xạ route và model từ quyết định định tuyến cuối cùng. Kiểm tra các ánh xạ khi triển khai, sau đó chỉ từ chối trước khi phát sinh phí nếu vẫn thiếu một trong ba giá trị. Ghi rõ trường thiếu để sửa.
3. Bắt đầu bằng showback để từng tenant đối soát phần chưa phân bổ. Rủi ro là các nhóm chưa phải trả tiền nên ít động lực giảm chi phí. Có thể giao người phụ trách và đặt cảnh báo ngân sách cho từng nhóm.

## Bài 3 · Routing và cascade

1. Trên [1.000 ticket giả lập](pareto.csv), ngưỡng **0,6** chuyển 17,4% sang Sonnet và giải quyết đúng 90,5%, vượt yêu cầu 90%. Khi chưa tính nhân công, chi phí mỗi ticket giải quyết được giảm từ 0,008186 xuống 0,001994 USD, tiết kiệm **75,64%**.
2. Với 1,50 USD mỗi ca chưa giải quyết, ngưỡng tốt nhất trong 11 ngưỡng chuyển lên **1,0**. Số ca cần người giảm từ 95 xuống 17, tiết kiệm 117 USD nhân công. Chi phí mỗi ticket giải quyết được giảm từ 0,15945 xuống 0,03454 USD. Nếu được chọn cả phương án gọi thẳng Sonnet thì phương án này rẻ nhất, 0,03413 USD.
3. Khi nhân công bằng 0, chỉ ngưỡng 1,0 đắt hơn Sonnet trực tiếp. Cả 1.000 ticket đều trả phí gọi Haiku rồi Sonnet, cùng đạt 98,3% nhưng tốn thêm 5%. Khi nhân công là 1,50 USD, ngay cả ngưỡng tốt nhất cũng đắt hơn Sonnet khoảng 1,2%.
4. Kiểm tra trên ticket thật chưa dùng để chọn ngưỡng, chia theo độ khó, ngôn ngữ và tenant. Đối chiếu độ tự tin với tỷ lệ đúng, đo chi phí chuyển người thực tế và p95 latency, TTFT khi phải gọi hai lần. Triển khai thử trên ít lưu lượng, theo dõi tỷ lệ mở lại ticket và đặt điều kiện quay về cấu hình cũ.

![Chi phí và tỷ lệ giải quyết theo ngưỡng cascade](pareto.png)

## Bài 4 · Prompt caching

1. Với Sonnet, hit rate hòa vốn là (hệ số ghi − 1)/(hệ số ghi − 0,05), bằng **20,83% cho 5 phút** và **51,28% cho 1 giờ**. Chọn 1 giờ khi nhiều lượt tái sử dụng cách nhau hơn 5 phút và chi phí kỳ vọng thấp hơn cả hai phương án còn lại. Ví dụ nếu 5 phút đã hit 80%, TTL 1 giờ phải hit trên 87,69% mới rẻ hơn.
2. Prefix ổn định cho 9/10 hit. Đưa mã đơn lên đầu chỉ còn 2/10 hit do chỉ A1 và B2 lặp lại. Mỗi mã mới làm đổi khóa của cả prefix, nên 8 lần trượt vẫn phải ghi với hệ số 1,25 ở TTL 5 phút.
3. Với 80% hit, 500 token đầu ra tốn 0,005 USD, chiếm **49,8%** của 0,01004 USD/request. Ở 100.000 request/ngày, tổng chi phí 30 ngày giảm từ 64.200 xuống 30.120 USD. Tiếp theo có thể yêu cầu trả lời ngắn, giới hạn token theo tác vụ và kiểm tra tỷ lệ giải quyết để tránh cắt mất thông tin.
4. Thí nghiệm llama.cpp cho thấy đặt phần ổn định trước giúp **giảm 66,5% TTFT trung vị**. Mỗi bố cục chạy 5 lượt, mỗi lượt dùng 10 mã đơn theo thứ tự của bài 4. Đổi thứ tự hai bố cục sau mỗi lượt. Thời gian tính từ lúc gửi request HTTP nội bộ đến khi nhận sự kiện token đầu tiên, bao gồm cả request đầu mỗi lượt.

| Bố cục | Hit phần ổn định | TTFT trung vị | TTFT p95 |
|---|---:|---:|---:|
| System, policy, tools trước | 45/50 (90%) | 35,54 ms | 111,05 ms |
| Mã đơn trước | 0/50 (0%) | 106,03 ms | 128,01 ms |

Dùng llama.cpp b6500, SmolLM2-135M-Instruct Q4_K_M, CPU 4 luồng, một slot, bật `cache_prompt`. Văn bản thực của `build_prompt` có 84 token khi chạy lạnh. Các con số 8.000 token trong bài toán chi phí là giả định. Quy ước hit khi số token cần xử lý lại dưới một nửa lượt lạnh. Log máy chủ xác nhận bố cục ổn định tái sử dụng 66 token, còn bố cục mã đơn trước chỉ tái sử dụng 8 token đầu. Một slot chỉ giữ ngữ cảnh gần nhất nên khi A1 và B2 xuất hiện lại sau mã khác, chúng không có hit như trong mô phỏng lưu mọi khóa. Lần đầu tiên mất 794,92 ms và vẫn được tính vào mẫu.

[100 lần đo](prefix_results.csv) · [Mã thí nghiệm](benchmark_prefix.py)

## Bài 5 · Semantic-cache trap

1. Ở ngưỡng 0,85, có 8 hit trên 16 cặp, trong đó 7 hit sai, tức **87,5%**. Khách có thể nhận trạng thái giao hàng của đơn khác. Khi kiểm tra thêm thực thể, chỉ còn 1 hit đúng và 0 hit sai.
2. Ngưỡng 0,95 cho 0 hit, bỏ lỡ cả 8 cặp cùng đáp án. Tỷ lệ sai bằng 0 theo quy ước khi mẫu số bằng 0, đồng thời không tiết kiệm lần gọi nào. Ngưỡng 0,80 kèm kiểm tra thực thể giữ được 3 hit đúng và 0 hit sai trên mẫu này.
3. Hai câu “Đơn #123 có được hoàn tiền?” và “Đơn #123 không được hoàn tiền?” có cùng tập mã. Bộ lọc cũng bỏ qua ngày viết bằng chữ, tên người và vai trò của các mã khi đổi thứ tự. Cần kiểm tra ý định và giới hạn cache theo người dùng.
4. Dùng **gemini-embedding-001** tạo 32 vector 3.072 chiều cho 16 cặp câu hỏi. So với trigram, điểm cosine trung bình của nhóm cùng đáp án tăng từ 0,747 lên 0,963, còn nhóm khác đáp án tăng từ 0,898 lên 0,908. Ở ngưỡng 0,85, tỷ lệ sai trong các hit giảm từ 87,5% xuống 50% vì số hit đúng tăng từ 1 lên 8. Tuy nhiên, số hit sai tăng từ 7 lên 8. Như vậy, xét trên cùng 16 cặp, nguy cơ trả lời nhầm vẫn tăng.

| Phương pháp | Ngưỡng | Hit đúng | Hit sai | Tỷ lệ sai trong các hit |
|---|---:|---:|---:|---:|
| Trigram | 0,85 | 1 | 7 | 87,5% |
| Gemini | 0,85 | 8 | 8 | 50,0% |
| Gemini | 0,90 | 8 | 5 | 38,5% |
| Gemini | 0,95 | 5 | 0 | 0% |
| Gemini kèm kiểm tra thực thể | 0,85 | 8 | 0 | 0% |
| E5 | 0,85 | 8 | 8 | 50,0% |
| E5 | 0,95 | 7 | 5 | 41,7% |
| E5 kèm kiểm tra thực thể | 0,85 | 8 | 0 | 0% |

Trên mẫu này, chọn **Gemini ở ngưỡng 0,85 kèm kiểm tra thực thể**. Nếu chỉ nâng ngưỡng lên 0,95 thì mất 3 hit đúng và kết quả rất nhạy với cách làm tròn. Ví dụ, cặp số 5 hỏi hủy hai đơn khác nhau có điểm 0,9499965, sát ngưỡng 0,95. Bảng trên dùng điểm gốc để xét hit. Cần kiểm tra thêm trên dữ liệu mới trước khi áp dụng thực tế.

Để đối chiếu, mô hình intfloat/multilingual-e5-small (ONNX int8) chạy tại máy dùng tiền tố `query: ` cho cả hai câu và lấy trung bình vector các token. Điểm trung bình của hai nhóm cùng và khác đáp án lần lượt là 0,968 và 0,957.

[Điểm Gemini từng cặp](gemini_results.csv) · [Mã chạy Gemini](benchmark_gemini.py) · [Điểm trigram và E5](embedding_results.csv) · [Mã chạy E5](benchmark_embeddings.py)

## Bài 6 · Log sampling

1. Giữ 8.538/50.000 log, giảm **5,86 lần** và giữ đủ 98/98 ERROR. Có 567/5.000 trace bắt buộc giữ, tương ứng 5.670 log, đã vượt mức 5.000 log để đạt 10 lần. Với 1 triệu log/ngày và 4 KB/log, chi phí giảm từ 2,10 xuống khoảng 0,36 USD/ngày.
2. Dùng cùng bucket giúp giữ các bước cùng mức log một cách nhất quán. Với trace thường, bucket dưới 1% giữ cả DEBUG và INFO, từ 1% đến dưới 10% giữ toàn bộ INFO. Tung đồng xu từng dòng dễ mất bước gọi công cụ ngay trước kết quả.
3. Lúc bắt đầu chưa biết tổng thời gian và chi phí. Head sampling có thể bỏ một trace ban đầu bình thường nhưng sau đó thử lại nhiều lần, vượt 10 giây hoặc 1 USD, làm mất dữ liệu để tìm nguyên nhân.
4. Dành ngân sách trước cho trace bắt buộc. Với phần còn lại, tăng tỷ lệ giữ trọn trace cho feature cần điều tra trong một khung giờ, giảm tương ứng ở nhóm lưu lượng lớn và tự động khôi phục sau đó. Theo dõi cả số event lẫn GB để kiểm soát phí.

## Bài 7 · Cut-validation gate

1. Trong [bốn lần chạy gate](gate_results.txt), Haiku toàn bộ rẻ nhất với 0,00049 USD/ticket, giảm 94%. Điểm 0,818 dưới 0,90 và giảm 0,102 so với baseline 0,920, vượt mức giảm cho phép 0,020. Chỉ cascade 0,6 qua gate với điểm 0,905, p95 latency 3.900 ms, p95 TTFT 700 ms và tiết kiệm 76%. Baseline của bài này lấy từ JSON riêng.
2. Scale-to-zero giữ điểm 0,920 nhưng p95 TTFT là 8.900 ms và p95 latency là 9.400 ms. Có thể tắt máy khi vắng tải, chuyển request sang dịch vụ đã sẵn sàng trong lúc khởi động lại. Đo cả phí dự phòng và kiểm tra lại hai giới hạn 800 ms và 4.000 ms trước khi triển khai.
3. Phương án đưa mã đơn lên đầu tăng chi phí từ 0,00819 lên 0,00910 USD/ticket, khoảng 11%. Gate yêu cầu tiết kiệm thực sự để tránh ghi nhận một thay đổi ngang giá hoặc đắt hơn thành khoản giảm chi phí.
4. Chạy gate trong CI cho mỗi thay đổi router, model hoặc cache và kiểm tra lại trên lưu lượng thử trước khi mở rộng. Mã thoát 1 chặn triển khai. Đề xuất chỉ cho phép ngoại lệ có thời hạn khi chủ dịch vụ và người phụ trách SLO cùng phê duyệt, ghi rõ lý do và kế hoạch khôi phục.

## Chạy lại hai thí nghiệm tùy chọn

Từ thư mục `exercises/`, cài thêm `requests`, `onnxruntime` và `tokenizers` ngoài các thư viện trong `requirements.txt`.

- Bài 4 dùng [llama-server b6500](https://github.com/ggml-org/llama.cpp/releases/tag/b6500) và [SmolLM2-135M-Instruct-Q4_K_M.gguf](https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF). Chương trình tự mở máy chủ trên localhost rồi đóng khi kết thúc.
- Bài 5 với Gemini cần `python -m pip install -r ../requirements.txt`. Đặt `GEMINI_API_KEY` trong biến môi trường hoặc file `.env` ở thư mục gốc repo hay thư mục cha. Chạy `python benchmark_gemini.py` để gửi 32 câu mẫu tới Gemini và ghi lại `gemini_results.csv`. Không nộp file chứa khóa.
- Bài 5 với E5 dùng hai file `tokenizer.json` và `model_qint8_avx512_vnni.onnx` trong [thư mục ONNX của E5](https://huggingface.co/intfloat/multilingual-e5-small/tree/main/onnx). Đặt cả hai trong cùng thư mục.

```powershell
python benchmark_prefix.py "$env:TEMP/finops27/bin/llama-server.exe" "$env:TEMP/finops27/smol.gguf"
python benchmark_embeddings.py "$env:TEMP/finops27"
```
