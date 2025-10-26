#!/usr/bin/env python3
"""
GitHub仓库创建脚本
使用GitHub API创建新仓库
"""

import requests
import json
import os
import sys

def create_github_repo():
    """创建GitHub仓库"""
    
    # 仓库信息
    repo_name = "CONTRY-POKER"
    repo_description = "国旗识别系统 - PyQt6图形界面版本"
    
    # GitHub API URL
    api_url = f"https://api.github.com/user/repos"
    
    # 仓库配置
    repo_data = {
        "name": repo_name,
        "description": repo_description,
        "private": False,  # 设为公开仓库
        "auto_init": False,  # 不自动初始化README
        "gitignore_template": "",  # 不添加gitignore
        "license_template": ""  # 不添加license
    }
    
    print(f"🚀 准备创建GitHub仓库: {repo_name}")
    print(f"📝 描述: {repo_description}")
    print()
    
    # 获取GitHub Token
    token = input("请输入您的GitHub Personal Access Token: ").strip()
    
    if not token:
        print("❌ 需要GitHub Personal Access Token")
        print("💡 获取Token: https://github.com/settings/tokens")
        return False
    
    # 设置请求头
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "CONTRY-POKER-Creator"
    }
    
    try:
        print("📡 正在创建仓库...")
        response = requests.post(api_url, headers=headers, json=repo_data)
        
        if response.status_code == 201:
            repo_info = response.json()
            repo_url = repo_info["clone_url"]
            ssh_url = repo_info["ssh_url"]
            
            print("✅ 仓库创建成功！")
            print(f"🌐 仓库URL: {repo_info['html_url']}")
            print(f"📋 HTTPS URL: {repo_url}")
            print(f"🔑 SSH URL: {ssh_url}")
            print()
            
            # 更新本地Git配置
            print("🔧 更新本地Git配置...")
            os.system(f"git remote add origin {repo_url}")
            
            print("📤 推送代码到远程仓库...")
            os.system("git push -u origin main")
            
            print("🎉 完成！仓库已创建并推送代码")
            return True
            
        else:
            print(f"❌ 创建失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ 网络错误: {e}")
        return False
    except Exception as e:
        print(f"❌ 未知错误: {e}")
        return False

def main():
    """主函数"""
    print("🏳️ GitHub仓库创建工具")
    print("=" * 50)
    
    # 检查是否在Git仓库中
    if not os.path.exists(".git"):
        print("❌ 当前目录不是Git仓库")
        return
    
    # 检查是否有未提交的更改
    result = os.system("git diff --quiet")
    if result != 0:
        print("⚠️ 检测到未提交的更改，请先提交")
        return
    
    # 创建仓库
    success = create_github_repo()
    
    if success:
        print("\n🎯 下一步:")
        print("1. 访问您的GitHub仓库页面")
        print("2. 检查代码是否正确推送")
        print("3. 可以添加README.md文件")
    else:
        print("\n💡 手动创建步骤:")
        print("1. 访问 https://github.com/new")
        print("2. 仓库名称: CONTRY-POKER")
        print("3. 描述: 国旗识别系统 - PyQt6图形界面版本")
        print("4. 选择Public")
        print("5. 不要勾选任何初始化选项")
        print("6. 点击Create repository")

if __name__ == "__main__":
    main()
