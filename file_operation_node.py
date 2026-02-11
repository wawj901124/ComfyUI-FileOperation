import os
import shutil
import glob
from typing import Tuple

class FileMoveCopyNode:
    """
    ComfyUI文件移动/复制节点（含子文件夹扫描开关）
    """
    @classmethod
    def INPUT_TYPES(cls) -> dict:
        return {
            "required": {
                "源目录": ("STRING", {
                    "multiline": False,       
                    "default": "",            
                    "placeholder": "示例：D:/图片素材 或 /home/user/images",
                    "tooltip": "请填写文件所在的源目录绝对路径"
                }),
                "目标目录": ("STRING", {
                    "multiline": False,
                    "default": "",
                    "placeholder": "示例：D:/处理后素材 或 /home/user/processed",
                    "tooltip": "请填写文件要移动/复制到的目标目录绝对路径"
                }),
                "文件后缀": ("STRING", {
                    "multiline": False,
                    "default": ".png",
                    "placeholder": "示例：.png .txt .jpg（需包含英文点号）",
                    "tooltip": "指定要处理的文件后缀，需以英文点号开头"
                }),
                "操作类型": (["复制", "移动"], {
                    "default": "复制",
                    "tooltip": "选择对文件执行的操作：复制（保留源文件）/移动（删除源文件）"
                }),
                "是否覆盖已存在文件": ("BOOLEAN", {
                    "default": False,
                    "tooltip": "若目标目录有同名文件，True=直接覆盖，False=自动重命名（如file_1.png）"
                }),
                "是否扫描子文件夹": ("BOOLEAN", {  # 输入端勾选开关
                    "default": False,
                    "tooltip": "True=扫描源目录下所有子文件夹（递归），False=仅扫描源目录根目录"
                })
            }
        }

    RETURN_TYPES = ("STRING",)          
    RETURN_NAMES = ("操作后的文件路径",)  
    FUNCTION = "execute_file_operation" 
    CATEGORY = "文件操作"                
    DESCRIPTION = "批量移动/复制指定目录下指定后缀的文件（支持递归扫描子文件夹），并返回操作后的文件路径"

    def execute_file_operation(
        self, 
        源目录: str, 
        目标目录: str, 
        文件后缀: str, 
        操作类型: str, 
        是否覆盖已存在文件: bool,
        是否扫描子文件夹: bool
    ) -> Tuple[str]:
        try:
            # 参数校验
            if not 源目录.strip():
                raise ValueError("源目录不能为空，请填写有效路径")
            if not 目标目录.strip():
                raise ValueError("目标目录不能为空，请填写有效路径")
            if not 文件后缀.startswith("."):
                raise ValueError(f"文件后缀格式错误：{文件后缀}，需以英文点号开头（如.png）")

            # 路径处理
            源目录 = os.path.abspath(源目录.strip())
            目标目录 = os.path.abspath(目标目录.strip())

            # 检查源目录
            if not os.path.isdir(源目录):
                raise FileNotFoundError(f"源目录不存在或不是有效目录：{源目录}")

            # 创建目标目录
            os.makedirs(目标目录, exist_ok=True)

            # 匹配文件（根据开关控制是否递归）
            matched_files = []
            if 是否扫描子文件夹:
                file_pattern = os.path.join(源目录, "**", f"*{文件后缀}")
                matched_files = glob.glob(file_pattern, recursive=True)
            else:
                file_pattern = os.path.join(源目录, f"*{文件后缀}")
                matched_files = glob.glob(file_pattern)
            
            if not matched_files:
                扫描范围提示 = "源目录及其所有子文件夹" if 是否扫描子文件夹 else "源目录根目录"
                raise FileNotFoundError(f"在{扫描范围提示}中未找到后缀为 {文件后缀} 的文件")

            # 处理文件复制/移动
            result_paths = []
            for src_file in matched_files:
                file_name = os.path.basename(src_file)
                dst_file = os.path.join(目标目录, file_name)

                # 同名文件处理
                if not 是否覆盖已存在文件 and os.path.exists(dst_file):
                    name, ext = os.path.splitext(file_name)
                    counter = 1
                    while os.path.exists(os.path.join(目标目录, f"{name}_{counter}{ext}")):
                        counter += 1
                    dst_file = os.path.join(目标目录, f"{name}_{counter}{ext}")

                # 执行操作
                if 操作类型 == "复制":
                    shutil.copy2(src_file, dst_file)
                else:
                    shutil.move(src_file, dst_file)

                result_paths.append(dst_file)

            # 输出路径拼接
            output = "\n".join(result_paths)
            return (output,)

        except Exception as e:
            error_msg = f"操作失败：{str(e)}"
            return (error_msg,)

# 节点注册
NODE_CLASS_MAPPINGS = {
    "FileMoveCopyNode": FileMoveCopyNode
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "FileMoveCopyNode": "文件移动/复制节点"
}