# 导入节点映射，让ComfyUI能识别自定义节点
from .file_operation_node import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

# 暴露必要的变量（ComfyUI加载插件的规范）
__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']