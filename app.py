import streamlit as st
import cv2
import numpy as np
from PIL import Image
import tempfile
import os
from flag_detector import FlagDetector
from flag_classifier import FlagClassifier
import json

class FlagRecognitionApp:
    """国旗识别应用程序"""
    
    def __init__(self):
        """初始化应用程序"""
        self.detector = None
        self.classifier = None
        self._initialize_models()
    
    def _initialize_models(self):
        """初始化模型"""
        try:
            with st.spinner("正在加载模型..."):
                self.detector = FlagDetector()
                self.classifier = FlagClassifier()
            st.success("模型加载成功！")
        except Exception as e:
            st.error(f"模型加载失败: {e}")
    
    def process_image(self, image_file) -> dict:
        """
        处理上传的图片
        
        Args:
            image_file: 上传的图片文件
            
        Returns:
            处理结果字典
        """
        # 保存上传的图片到临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
            tmp_file.write(image_file.read())
            tmp_path = tmp_file.name
        
        try:
            # 检测国旗
            detections = self.detector.detect_flags(tmp_path)
            
            if not detections:
                return {
                    'success': False,
                    'message': '未检测到国旗',
                    'detections': [],
                    'image': None
                }
            
            # 对检测到的国旗进行分类
            classified_detections = self.classifier.classify_flags_from_detections(tmp_path, detections)
            
            # 生成可视化结果
            result_image = self.detector.visualize_detections(tmp_path, classified_detections)
            
            # 获取检测摘要
            summary = self.detector.get_detection_summary(classified_detections)
            
            return {
                'success': True,
                'detections': classified_detections,
                'summary': summary,
                'image': result_image
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'处理图片时出错: {e}',
                'detections': [],
                'image': None
            }
        finally:
            # 清理临时文件
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

def main():
    """主函数"""
    st.set_page_config(
        page_title="国旗识别系统",
        page_icon="🏳️",
        layout="wide"
    )
    
    st.title("🏳️ 国旗识别系统")
    st.markdown("---")
    
    # 创建应用程序实例
    if 'app' not in st.session_state:
        st.session_state.app = FlagRecognitionApp()
    
    app = st.session_state.app
    
    # 侧边栏
    st.sidebar.title("设置")
    confidence_threshold = st.sidebar.slider(
        "检测置信度阈值",
        min_value=0.1,
        max_value=1.0,
        value=0.5,
        step=0.1
    )
    
    # 主界面
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📁 上传图片")
        uploaded_file = st.file_uploader(
            "选择包含国旗的图片",
            type=['jpg', 'jpeg', 'png', 'bmp'],
            help="支持 JPG, JPEG, PNG, BMP 格式"
        )
        
        if uploaded_file is not None:
            # 显示原始图片
            image = Image.open(uploaded_file)
            st.image(image, caption="原始图片", use_column_width=True)
            
            # 处理按钮
            if st.button("🔍 开始识别", type="primary"):
                if app.detector and app.classifier:
                    # 处理图片
                    result = app.process_image(uploaded_file)
                    
                    if result['success']:
                        st.session_state.result = result
                        st.success("识别完成！")
                    else:
                        st.error(result['message'])
                else:
                    st.error("模型未正确加载，请刷新页面重试")
    
    with col2:
        st.subheader("📊 识别结果")
        
        if 'result' in st.session_state and st.session_state.result['success']:
            result = st.session_state.result
            
            # 显示结果图片
            if result['image'] is not None:
                st.image(result['image'], caption="检测结果", use_column_width=True)
            
            # 显示检测摘要
            summary = result['summary']
            st.markdown("### 📈 检测摘要")
            
            col_summary1, col_summary2 = st.columns(2)
            with col_summary1:
                st.metric("检测到的国旗数量", summary['total_flags'])
                st.metric("平均置信度", f"{summary['average_confidence']:.2f}")
            
            with col_summary2:
                if summary['largest_flag']:
                    st.metric("最大国旗", summary['largest_flag']['country'])
                if summary['smallest_flag']:
                    st.metric("最小国旗", summary['smallest_flag']['country'])
            
            # 显示检测到的国家
            st.markdown("### 🌍 检测到的国家")
            countries = summary['countries']
            if countries:
                for country in countries:
                    st.write(f"• {country}")
            else:
                st.write("未检测到任何国家")
            
            # 详细检测结果
            st.markdown("### 🔍 详细检测结果")
            detections = result['detections']
            
            for i, detection in enumerate(detections):
                with st.expander(f"国旗 {i+1}: {detection.get('classified_country', detection['country'])}"):
                    col_det1, col_det2 = st.columns(2)
                    
                    with col_det1:
                        st.write("**位置信息:**")
                        bbox = detection['bbox']
                        st.write(f"• 左上角: ({bbox['x1']:.1f}, {bbox['y1']:.1f})")
                        st.write(f"• 右下角: ({bbox['x2']:.1f}, {bbox['y2']:.1f})")
                        st.write(f"• 中心点: ({bbox['center_x']:.1f}, {bbox['center_y']:.1f})")
                        st.write(f"• 尺寸: {bbox['width']:.1f} × {bbox['height']:.1f}")
                    
                    with col_det2:
                        st.write("**识别信息:**")
                        st.write(f"• 检测置信度: {detection['confidence']:.2f}")
                        if 'classification_confidence' in detection:
                            st.write(f"• 分类置信度: {detection['classification_confidence']:.2f}")
                        
                        # 显示前5个预测结果
                        if 'top5_predictions' in detection:
                            st.write("**前5个预测:**")
                            for j, pred in enumerate(detection['top5_predictions'][:3]):
                                st.write(f"{j+1}. {pred['country']}: {pred['confidence']:.2f}")
                    
                    # 国家详细信息
                    if 'classified_country' in detection:
                        country_info = app.classifier.get_country_info(detection['classified_country'])
                        st.write("**国家信息:**")
                        col_info1, col_info2 = st.columns(2)
                        with col_info1:
                            st.write(f"• 中文名: {country_info['name']}")
                            st.write(f"• 英文名: {country_info['name_en']}")
                            st.write(f"• 大洲: {country_info['continent']}")
                        with col_info2:
                            st.write(f"• 首都: {country_info['capital']}")
                            st.write(f"• 人口: {country_info['population']}")
                            st.write(f"• 面积: {country_info['area']}")
            
            # 导出结果
            st.markdown("### 💾 导出结果")
            if st.button("📥 下载检测结果 (JSON)"):
                result_data = {
                    'detections': detections,
                    'summary': summary,
                    'timestamp': str(np.datetime64('now'))
                }
                json_str = json.dumps(result_data, ensure_ascii=False, indent=2)
                st.download_button(
                    label="下载 JSON 文件",
                    data=json_str,
                    file_name="flag_detection_results.json",
                    mime="application/json"
                )
        
        else:
            st.info("请上传图片并点击'开始识别'按钮")
    
    # 页脚
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666;'>
            <p>国旗识别系统 | 基于深度学习的智能识别</p>
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()

