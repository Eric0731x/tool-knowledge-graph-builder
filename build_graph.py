import re
import json
from typing import List, Dict, Any, Tuple

class ToolKnowledgeGraphBuilder:
    """
    定制化知识图谱构建器
    用于从结构化/半结构化数据源中提取工具的元数据，并构建为三元组图谱。
    """

    def __init__(self):
        # 初始化图谱存储结构
        self.graph: List[List[Any]] = []
        # 可选：定义标准关系类型，便于统一管理
        self.RELATION_TYPES = {
            'is_a': 'is a',
            'has_functionality': 'has the functionality that',
            'inputs': 'inputs',
            'outputs': 'outputs',
            'sourced_from': 'is sourced from',
            'needs_check': 'needs',
            'no_need_check': 'does not need',
            'input_of': 'is the input of',
            'output_of': 'is the output of'
        }

    def load_tool_metadata_from_python_modules(self, module_names: List[str]) -> List[Dict]:
        """
        【定制点1】从Python模块中加载工具元数据（通过解析函数docstring或装饰器）
        示例数据源：Python包中的函数
        """
        tools_metadata = []
        import importlib

        for module_name in module_names:
            try:
                module = importlib.import_module(module_name)
                for attr_name in dir(module):
                    attr = getattr(module, attr_name)
                    if callable(attr) and not attr_name.startswith('_'):
                        # 尝试从docstring中提取信息
                        doc = attr.__doc__ or ""
                        metadata = self._parse_docstring_for_metadata(attr_name, doc)
                        if metadata:
                            tools_metadata.append(metadata)
            except Exception as e:
                print(f"⚠️  加载模块 {module_name} 时出错: {e}")

        return tools_metadata

    def load_tool_metadata_from_api_specs(self, spec_files: List[str]) -> List[Dict]:
        """
        【定制点2】从API规范文件（如OpenAPI/Swagger JSON）加载元数据
        示例数据源：RESTful API 的 swagger.json
        """
        tools_metadata = []
        import json

        for file_path in spec_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    spec = json.load(f)
                    # 假设每个 path 对应一个工具
                    for path, methods in spec.get('paths', {}).items():
                        for method, details in methods.items():
                            tool_name = details.get('operationId', f"API_{path.replace('/', '_')}_{method}")
                            description = details.get('summary', '') + " " + details.get('description', '')
                            # 提取输入参数
                            inputs = []
                            for param in details.get('parameters', []):
                                inputs.append(param.get('name', ''))
                            # 提取请求体
                            if 'requestBody' in details:
                                content = details['requestBody'].get('content', {})
                                for mime, schema_info in content.items():
                                    if 'schema' in schema_info:
                                        # 简化处理：假设schema的title或description代表输入类型
                                        schema = schema_info['schema']
                                        input_type = schema.get('title', schema.get('description', 'RequestBody'))
                                        inputs.append(input_type)
                            # 提取输出
                            outputs = []
                            responses = details.get('responses', {})
                            for status, resp in responses.items():
                                if 'content' in resp:
                                    for mime, schema_info in resp['content'].items():
                                        if 'schema' in schema_info:
                                            schema = schema_info['schema']
                                            output_type = schema.get('title', schema.get('description', f'Response_{status}'))
                                            outputs.append(output_type)

                            metadata = {
                                'tool_name': tool_name,
                                'functionality': description.strip(),
                                'inputs': inputs,
                                'outputs': outputs,
                                'source': f'Web API ({file_path})',
                                'needs_safety_check': False  # 默认值，可根据实际spec调整
                            }
                            tools_metadata.append(metadata)
            except Exception as e:
                print(f"⚠️  解析API规范文件 {file_path} 时出错: {e}")

        return tools_metadata

    def load_tool_metadata_from_config_files(self, config_files: List[str]) -> List[Dict]:
        """
        【定制点3】从自定义配置文件（如YAML/JSON）加载元数据
        示例数据源：手动编写的 tools_config.yaml
        """
        tools_metadata = []
        import yaml  # 需要 pip install pyyaml

        for file_path in config_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    config = yaml.safe_load(f)
                    # 假设配置文件是一个工具列表
                    for tool_config in config.get('tools', []):
                        metadata = {
                            'tool_name': tool_config.get('name'),
                            'functionality': tool_config.get('description', ''),
                            'inputs': tool_config.get('inputs', []),
                            'outputs': tool_config.get('outputs', []),
                            'source': tool_config.get('source', 'Unknown'),
                            'needs_safety_check': tool_config.get('needs_safety_check', False)
                        }
                        tools_metadata.append(metadata)
            except Exception as e:
                print(f"⚠️  加载配置文件 {file_path} 时出错: {e}")

        return tools_metadata

    def _parse_docstring_for_metadata(self, func_name: str, docstring: str) -> Dict:
        """
        【定制点4】核心：从Python函数的docstring中解析元数据
        您需要根据您团队的docstring规范来定制这个函数！
        """
        if not docstring:
            return {}

        lines = docstring.strip().split('\n')
        metadata = {
            'tool_name': func_name,
            'functionality': '',
            'inputs': [],
            'outputs': [],
            'source': 'Python Function',
            'needs_safety_check': False
        }

        # 简单状态机解析
        current_section = None
        for line in lines:
            line = line.strip()
            if line.lower().startswith('功能:'):
                current_section = 'functionality'
                metadata['functionality'] = line[3:].strip()
            elif line.lower().startswith('输入:'):
                current_section = 'inputs'
                # 提取冒号后的内容
                inputs_str = line[3:].strip()
                if inputs_str:
                    # 假设输入用逗号分隔
                    metadata['inputs'] = [inp.strip() for inp in inputs_str.split(',')]
            elif line.lower().startswith('输出:'):
                current_section = 'outputs'
                outputs_str = line[3:].strip()
                if outputs_str:
                    metadata['outputs'] = [out.strip() for out in outputs_str.split(',')]
            elif line.lower().startswith('来源:'):
                metadata['source'] = line[3:].strip()
            elif line.lower().startswith('需要安全检查:'):
                val = line[8:].strip().lower()
                metadata['needs_safety_check'] = val in ['true', 'yes', '是', '1']
            elif current_section == 'functionality' and not line.startswith(('功能:', '输入:', '输出:', '来源:', '需要安全检查:')):
                metadata['functionality'] += ' ' + line
            # 可以添加更多自定义字段...

        return metadata if metadata['tool_name'] else {}

    def build_graph(self, tools_metadata: List[Dict]) -> List[List[Any]]:
        """
        核心：根据元数据构建知识图谱三元组
        """
        self.graph = []
        all_inputs = set()
        all_outputs = set()

        for tool in tools_metadata:
            tool_name = tool['tool_name']
            triples = [tool_name]

            # 添加关系三元组
            if tool.get('functionality'):
                triples.append([self.RELATION_TYPES['has_functionality'], tool['functionality']])
            if tool.get('inputs'):
                for inp in tool['inputs']:
                    triples.append([self.RELATION_TYPES['inputs'], inp])
                    all_inputs.add(inp)
            if tool.get('outputs'):
                for out in tool['outputs']:
                    triples.append([self.RELATION_TYPES['outputs'], out])
                    all_outputs.add(out)
            if tool.get('source'):
                triples.append([self.RELATION_TYPES['sourced_from'], tool['source']])
            if tool.get('needs_safety_check'):
                triples.append([self.RELATION_TYPES['needs_check'], 'safety check'])
            else:
                triples.append([self.RELATION_TYPES['no_need_check'], 'safety check'])

            self.graph.append(triples)

        # 可选：添加数据类型的反向链接 (is the input of / is the output of)
        for inp in all_inputs:
            input_triples = [inp]
            for tool in tools_metadata:
                if inp in tool.get('inputs', []):
                    input_triples.append([self.RELATION_TYPES['input_of'], tool['tool_name']])
            if len(input_triples) > 1:  # 如果有至少一个工具使用它作为输入
                self.graph.append(input_triples)

        for out in all_outputs:
            output_triples = [out]
            for tool in tools_metadata:
                if out in tool.get('outputs', []):
                    output_triples.append([self.RELATION_TYPES['output_of'], tool['tool_name']])
            if len(output_triples) > 1:
                self.graph.append(output_triples)

        return self.graph

    def save_graph_to_file(self, filepath: str, format: str = 'txt'):
        """
        【定制点5】保存图谱到文件
        """
        if format == 'txt':
            with open(filepath, 'w', encoding='utf-8') as f:
                for triple_list in self.graph:
                    f.write(str(triple_list) + '\n')
        elif format == 'json':
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.graph, f, ensure_ascii=False, indent=2)

    def run(self, config: Dict):
        """
        主执行函数
        """
        all_metadata = []

        # 根据配置加载不同来源的数据
        if config.get('python_modules'):
            print("📥 正在从Python模块加载...")
            all_metadata.extend(self.load_tool_metadata_from_python_modules(config['python_modules']))

        if config.get('api_specs'):
            print("📥 正在从API规范加载...")
            all_metadata.extend(self.load_tool_metadata_from_api_specs(config['api_specs']))

        if config.get('config_files'):
            print("📥 正在从配置文件加载...")
            all_metadata.extend(self.load_tool_metadata_from_config_files(config['config_files']))

        print(f"✅ 共加载 {len(all_metadata)} 个工具")

        # 构建图谱
        print("🧩 正在构建知识图谱...")
        graph = self.build_graph(all_metadata)

        # 保存图谱
        output_file = config.get('output_file', 'tool_knowledge_graph.txt')
        output_format = config.get('output_format', 'txt')
        self.save_graph_to_file(output_file, output_format)

        print(f"🎉 知识图谱已保存至: {output_file}")
        return graph

# ======== 使用示例 ========

if __name__ == "__main__":
    # 【定制点6】配置您的数据源

    CONFIG = {
    # ... 其他配置 ...

    # 修改这里！指向 config 目录下的文件
    'config_files': ['config/tools_config.yaml'],  # ✅ 正确路径

    # 输出文件也放到 output 目录
    'output_file': 'output/custom_tool_graph.txt',  # ✅ 正确路径
    'output_format': 'txt'
}

    builder = ToolKnowledgeGraphBuilder()
    graph = builder.run(CONFIG)

    # 打印前几个三元组预览
    print("\n🔍 图谱预览 (前3项):")
    for i, item in enumerate(graph[:3]):
        print(f"{i+1}: {item}")