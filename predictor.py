#!/usr/bin/env python3
"""
诉讼胜率预测引擎 - zhang-litigation-predictor核心
九章法律AI帝国
"""

import json
import re
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from pathlib import Path


@dataclass
class EvidenceItem:
    """证据项"""
    name: str
    type: str  # 书证/物证/证人证言/电子数据等
    strength: int  # 证明力 0-100
    completeness: int  # 完整度 0-100
    description: str = ""


@dataclass
class PredictionResult:
    """预测结果"""
    win_probability: int  # 胜率 0-100
    confidence: str  # high/medium/low
    assessment: str  # 综合评估
    evidence_score: int  # 证据得分
    legal_score: int  # 法律得分
    case_score: int  # 类案得分
    judge_score: int  # 法官得分
    procedure_score: int  # 程序得分
    risks: List[Dict[str, Any]]
    recommendations: List[str]
    similar_cases: List[Dict[str, Any]]
    generated_at: str


class LitigationPredictor:
    """
    诉讼胜率预测引擎
    
    基于九章案例库和AI模型，预测诉讼结果
    """
    
    def __init__(self, case_db_path: Optional[str] = None):
        """
        初始化预测引擎
        
        Args:
            case_db_path: 案例库路径
        """
        self.case_db_path = case_db_path or "/root/.openclaw/workspace/skills/.evolution-data/case_library.json"
        self.case_db = self._load_case_db()
        
        # 评估维度权重
        self.weights = {
            'evidence': 0.30,
            'legal': 0.25,
            'case': 0.20,
            'judge': 0.15,
            'procedure': 0.10
        }
    
    def _load_case_db(self) -> List[Dict]:
        """加载案例库"""
        if Path(self.case_db_path).exists():
            with open(self.case_db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def predict(self,
                case_type: str,
                plaintiff_claims: List[str],
                defendant_defenses: Optional[List[str]] = None,
                evidence_list: Optional[List[EvidenceItem]] = None,
                court: Optional[str] = None,
                claim_amount: Optional[str] = None,
                case_summary: Optional[str] = None) -> PredictionResult:
        """
        预测诉讼胜率
        
        Args:
            case_type: 案件类型（合同纠纷/劳动争议等）
            plaintiff_claims: 原告诉求
            defendant_defenses: 被告抗辩
            evidence_list: 证据列表
            court: 管辖法院
            claim_amount: 标的额
            case_summary: 案情摘要
            
        Returns:
            PredictionResult对象
        """
        print(f"🎯 开始预测: {case_type}")
        if court:
            print(f"   管辖法院: {court}")
        
        # 各维度评分
        evidence_score = self._evaluate_evidence(evidence_list)
        legal_score = self._evaluate_legal_basis(case_type, plaintiff_claims, defendant_defenses)
        case_score = self._evaluate_similar_cases(case_type, court)
        judge_score = self._evaluate_judge_tendency(court, case_type)
        procedure_score = self._evaluate_procedure(case_type, evidence_list)
        
        # 综合评分
        total_score = (
            evidence_score * self.weights['evidence'] +
            legal_score * self.weights['legal'] +
            case_score * self.weights['case'] +
            judge_score * self.weights['judge'] +
            procedure_score * self.weights['procedure']
        )
        
        # 胜率转换
        win_probability = int(total_score)
        
        # 置信度判断
        if win_probability >= 80:
            confidence = "high"
            assessment = "证据充分，法律依据明确，建议积极诉讼"
        elif win_probability >= 60:
            confidence = "medium"
            assessment = "证据基本充分，存在一定争议，建议补强证据"
        elif win_probability >= 40:
            confidence = "low"
            assessment = "证据不足或法律适用有争议，建议谨慎评估"
        else:
            confidence = "uncertain"
            assessment = "证据薄弱，胜诉困难，建议考虑其他方案"
        
        # 风险分析
        risks = self._analyze_risks(evidence_list, defendant_defenses, case_type)
        
        # 策略建议
        recommendations = self._generate_recommendations(
            win_probability, evidence_score, legal_score, risks
        )
        
        # 相似案例
        similar_cases = self._find_similar_cases(case_type, court, limit=5)
        
        return PredictionResult(
            win_probability=win_probability,
            confidence=confidence,
            assessment=assessment,
            evidence_score=int(evidence_score),
            legal_score=int(legal_score),
            case_score=int(case_score),
            judge_score=int(judge_score),
            procedure_score=int(procedure_score),
            risks=risks,
            recommendations=recommendations,
            similar_cases=similar_cases,
            generated_at=datetime.now().isoformat()
        )
    
    def _evaluate_evidence(self, evidence_list: Optional[List[EvidenceItem]]) -> int:
        """评估证据充分度"""
        if not evidence_list:
            return 50  # 无证据默认中等
        
        total_score = 0
        for evidence in evidence_list:
            item_score = (evidence.strength + evidence.completeness) / 2
            total_score += item_score
        
        avg_score = total_score / len(evidence_list)
        return min(int(avg_score), 100)
    
    def _evaluate_legal_basis(self, case_type: str, 
                              plaintiff_claims: List[str],
                              defendant_defenses: Optional[List[str]]) -> int:
        """评估法律依据充分度"""
        # 基于案件类型和诉求的法律支持度
        legal_support_map = {
            '合同纠纷': 85,
            '劳动争议': 75,
            '侵权纠纷': 70,
            '知识产权': 80,
            '婚姻家庭': 65,
            '继承纠纷': 70,
            '建设工程': 75,
            '公司股权': 60
        }
        
        base_score = legal_support_map.get(case_type, 70)
        
        # 根据诉求合理性调整
        if plaintiff_claims and len(plaintiff_claims) > 0:
            base_score += min(len(plaintiff_claims) * 2, 10)
        
        # 被告抗辩影响
        if defendant_defenses:
            base_score -= min(len(defendant_defenses) * 5, 15)
        
        return max(min(base_score, 100), 30)
    
    def _evaluate_similar_cases(self, case_type: str, court: Optional[str]) -> int:
        """评估类案支持度"""
        if not self.case_db:
            return 70  # 无案例库默认中等
        
        # 筛选同类案例
        similar_cases = [
            case for case in self.case_db
            if case.get('case_type') == case_type or
            case.get('case_cause', '').find(case_type) >= 0
        ]
        
        if not similar_cases:
            return 70
        
        # 计算胜诉率
        win_cases = [
            case for case in similar_cases
            if self._is_win_case(case)
        ]
        
        win_rate = len(win_cases) / len(similar_cases) * 100
        return int(win_rate)
    
    def _is_win_case(self, case: Dict) -> bool:
        """判断案例是否为胜诉"""
        result = case.get('judgment_result', '')
        win_keywords = ['胜诉', '支持', '驳回', '维持']
        return any(kw in result for kw in win_keywords)
    
    def _evaluate_judge_tendency(self, court: Optional[str], case_type: str) -> int:
        """评估法官/法院倾向"""
        # 基于法院类型的一般倾向
        court_tendency = {
            '最高人民法院': 75,
            '高级人民法院': 70,
            '中级人民法院': 70,
            '基层人民法院': 65
        }
        
        if court:
            for key, score in court_tendency.items():
                if key in court:
                    return score
        
        return 70  # 默认
    
    def _evaluate_procedure(self, case_type: str, 
                           evidence_list: Optional[List[EvidenceItem]]) -> int:
        """评估程序因素"""
        score = 80  # 基础分
        
        # 时效检查（简化版）
        # TODO: 实现时效计算
        
        # 主体资格审查
        # TODO: 实现主体资格评估
        
        # 管辖评估
        # TODO: 实现管辖评估
        
        return score
    
    def _analyze_risks(self, evidence_list: Optional[List[EvidenceItem]],
                      defendant_defenses: Optional[List[str]],
                      case_type: str) -> List[Dict[str, Any]]:
        """分析潜在风险"""
        risks = []
        
        # 证据风险
        if not evidence_list or len(evidence_list) < 3:
            risks.append({
                'risk': '证据不足',
                'probability': 60,
                'impact': 'high',
                'mitigation': '补充收集证据，申请法院调查取证'
            })
        
        # 被告抗辩风险
        if defendant_defenses:
            for defense in defendant_defenses:
                risks.append({
                    'risk': f'被告抗辩: {defense}',
                    'probability': 50,
                    'impact': 'medium',
                    'mitigation': '提前准备应对证据和法律依据'
                })
        
        # 程序风险
        risks.append({
            'risk': '诉讼时效风险',
            'probability': 30,
            'impact': 'high',
            'mitigation': '确认时效，必要时主张时效中断'
        })
        
        return risks
    
    def _generate_recommendations(self, win_probability: int,
                                  evidence_score: int,
                                  legal_score: int,
                                  risks: List[Dict]) -> List[str]:
        """生成策略建议"""
        recommendations = []
        
        if win_probability >= 80:
            recommendations.append("证据充分，建议积极起诉")
            recommendations.append("可申请财产保全")
        elif win_probability >= 60:
            recommendations.append("建议补强证据后再起诉")
            if evidence_score < 70:
                recommendations.append("重点补充证据链薄弱环节")
        else:
            recommendations.append("建议先尝试调解或仲裁")
            recommendations.append("评估诉讼成本与预期收益")
        
        if legal_score < 70:
            recommendations.append("深入研究法律适用问题")
        
        for risk in risks:
            if risk['probability'] > 50:
                recommendations.append(f"应对风险: {risk['mitigation']}")
        
        return recommendations
    
    def _find_similar_cases(self, case_type: str, court: Optional[str],
                           limit: int = 5) -> List[Dict[str, Any]]:
        """查找相似案例"""
        if not self.case_db:
            return []
        
        similar_cases = [
            case for case in self.case_db
            if case.get('case_type') == case_type or
            case.get('case_cause', '').find(case_type) >= 0
        ]
        
        # 按年份排序，取最新的
        similar_cases.sort(
            key=lambda x: x.get('judgment_date', ''),
            reverse=True
        )
        
        result = []
        for case in similar_cases[:limit]:
            result.append({
                'case_number': case.get('case_number', ''),
                'court': case.get('court', ''),
                'case_cause': case.get('case_cause', ''),
                'judgment_date': case.get('judgment_date', ''),
                'judgment_result': case.get('judgment_result', ''),
                'similarity': 85  # TODO: 实现相似度计算
            })
        
        return result
    
    def generate_report(self, result: PredictionResult) -> Dict:
        """生成详细报告"""
        return {
            'prediction': asdict(result),
            'timestamp': datetime.now().isoformat(),
            'model_version': '1.0.0',
            'disclaimer': '本预测仅供参考，不构成法律意见'
        }


# 便捷函数
def predict_win_rate(case_type: str,
                     plaintiff_claims: List[str],
                     **kwargs) -> PredictionResult:
    """便捷函数: 预测胜率"""
    predictor = LitigationPredictor()
    return predictor.predict(
        case_type=case_type,
        plaintiff_claims=plaintiff_claims,
        **kwargs
    )


def quick_assessment(case_summary: str) -> Dict[str, Any]:
    """快速评估"""
    # 解析案情摘要
    predictor = LitigationPredictor()
    
    # 简化评估
    return {
        'quick_assessment': '基于案情摘要的快速评估',
        'suggested_next_steps': [
            '收集相关证据',
            '确认诉讼时效',
            '咨询专业律师'
        ],
        'estimated_complexity': '中等',
        'recommended_approach': '诉讼+调解并行'
    }


if __name__ == '__main__':
    # 测试
    predictor = LitigationPredictor()
    
    evidence = [
        EvidenceItem("合同", "书证", 90, 95, "书面合同完整"),
        EvidenceItem("付款凭证", "书证", 95, 100, "转账记录清晰"),
        EvidenceItem("催款函", "书证", 70, 80, "有催款记录")
    ]
    
    result = predictor.predict(
        case_type="合同纠纷",
        plaintiff_claims=["支付货款", "违约金"],
        defendant_defenses=["质量抗辩"],
        evidence_list=evidence,
        court="北京市朝阳区人民法院",
        claim_amount="100万"
    )
    
    print(f"\n预测结果:")
    print(f"胜率: {result.win_probability}%")
    print(f"置信度: {result.confidence}")
    print(f"评估: {result.assessment}")
