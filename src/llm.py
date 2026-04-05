"""
Module LLM
Xử lý giao tiếp với Ollama để suy luận LLM cục bộ
"""

import logging
import requests
import json
from typing import Optional, Dict
from src.config import OLLAMA_MODEL, OLLAMA_BASE_URL

logger = logging.getLogger(__name__)


class OllamaLLM:
    """
    Giao diện cho LLM cục bộ thông qua Ollama
    """

    def __init__(self, model_name: str = OLLAMA_MODEL, base_url: str = OLLAMA_BASE_URL):
        """
        Khởi tạo khách hàng OllamaLLM

        Tham số:
            model_name: Tên của mô hình cục bộ (ví dụ: gemma:2b)
            base_url: URL cơ sở cho API Ollama (mặc định: http://localhost:11434)
        """
        self.model_name = model_name
        self.base_url = base_url
        self.api_endpoint = f"{base_url}/api/generate"

    def check_connection(self) -> bool:
        """
        Kiểm tra xem dịch vụ Ollama có chạy và có thể truy cập được không

        Trả về:
            True nếu kết nối, False ngược lại
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            logger.info(f"Kết nối thành công đến Ollama tại {self.base_url}")
            return response.status_code == 200
        except requests.exceptions.ConnectionError:
            logger.error(f"Không kết nối được tới Ollama tại {self.base_url}")
            logger.error("Đảm bảo Ollama đang chạy: ollama serve")
            return False
        except Exception as e:
            logger.error(f"Kiểm tra kết nối thất bại: {str(e)}")
            return False

    def check_model_available(self) -> bool:
        """
        Kiểm tra xem mô hình được chỉ định có sẵn cục bộ trong Ollama hay không

        Trả về:
            True nếu mô hình khả dụng, False ngược lại
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code != 200:
                logger.error("Không thể lấy các mô hình khả dụng từ Ollama")
                return False

            data = response.json()
            available_models = [model["name"] for model in data.get("models", [])]

            if self.model_name in available_models:
                logger.info(f"Mô hình {self.model_name} khả dụng cục bộ")
                return True
            else:
                logger.error(
                    f"Mô hình {self.model_name} không tìm thấy trong Ollama. "
                    f"Các mô hình khả dụng: {available_models}"
                )
                logger.error(f"Kéo mô hình bằng: ollama pull {self.model_name}")
                return False

        except Exception as e:
            logger.error(f"Lỗi khi kiểm tra tính khả dụng của mô hình: {str(e)}")
            return False

    def generate(
        self, prompt: str, temperature: float = 0.7, max_tokens: int = 500, stream: bool = False
    ) -> Optional[str]:
        """
        Tạo phản hồi từ LLM cục bộ qua Ollama

        Tham số:
            prompt: Prompt nhập vào cho mô hình
            temperature: Nhiệt độ lấy mẫu (0.0-1.0)
            max_tokens: Số lượng token tối đa để tạo
            stream: Có phát trực tuyến phản hồi hay không

        Trả về:
            Phản hồi văn bản được tạo hoặc None nếu thất bại

        Ngoại lệ:
            ConnectionError: Nếu dịch vụ Ollama không thể truy cập được
        """
        try:
            logger.info(f"Đang tạo phản hồi với {self.model_name}...")

            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "temperature": temperature,
                "num_predict": max_tokens,
                "stream": stream,
            }

            response = requests.post(self.api_endpoint, json=payload, timeout=300)

            if response.status_code != 200:
                logger.error(f"API trả về mã trạng thái {response.status_code}")
                logger.error(f"Phản hồi: {response.text}")
                return None

            if stream:
                # Xử lý phản hồi phát trực tuyến
                full_response = ""
                for line in response.iter_lines():
                    if line:
                        try:
                            chunk = json.loads(line)
                            if "response" in chunk:
                                full_response += chunk["response"]
                        except json.JSONDecodeError:
                            continue
                return full_response.strip()
            else:
                # Xử lý phản hồi không phát trực tuyến
                data = response.json()
                result = data.get("response", "").strip()
                logger.info("Phản hồi được tạo thành công")
                return result

        except requests.exceptions.Timeout:
            logger.error(f"Timeout yêu cầu khi tạo với {self.model_name}")
            return None
        except requests.exceptions.ConnectionError:
            logger.error(f"Lỗi kết nối: Dịch vụ Ollama không chạy tại {self.base_url}")
            return None
        except Exception as e:
            logger.error(f"Lỗi khi tạo phản hồi: {str(e)}")
            return None

    def generate_with_streaming(self, prompt: str, temperature: float = 0.7) -> str:
        """
        Tạo phản hồi với phát trực tuyến (hữu ích cho đầu ra thời gian thực)

        Tham số:
            prompt: Prompt nhập vào
            temperature: Nhiệt độ lấy mẫu

        Trả về:
            Văn bản được tạo đầy đủ
        """
        return self.generate(prompt, temperature=temperature, stream=True) or ""
