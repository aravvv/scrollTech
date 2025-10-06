import React, { useState } from 'react';
import styled from 'styled-components';
import { toast } from 'react-toastify';

import { recordInteraction } from '../services/api';

const ItemContainer = styled.div`
  background: white;
  border-bottom: 1px solid #eee;
  padding: 1.5rem;
  transition: all 0.3s ease;

  &:hover {
    background: #fafafa;
  }
`;

const ItemHeader = styled.div`
  margin-bottom: 1rem;
`;

const Title = styled.h2`
  font-size: 1.2rem;
  font-weight: 600;
  color: #333;
  margin-bottom: 0.5rem;
  line-height: 1.4;
`;

const SourceInfo = styled.div`
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
`;

const Source = styled.span`
  background: #667eea;
  color: white;
  padding: 0.2rem 0.5rem;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 500;
`;

const Category = styled.span`
  background: #e0e7ff;
  color: #3730a3;
  padding: 0.2rem 0.5rem;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 500;
`;

const Content = styled.div`
  color: #666;
  line-height: 1.6;
  margin-bottom: 1.5rem;
  font-size: 0.95rem;
`;

const AIInsightsSection = styled.div`
  background: #f8fafc;
  border-radius: 8px;
  padding: 1rem;
  margin-bottom: 1rem;
`;

const InsightTitle = styled.h3`
  font-size: 1rem;
  color: #333;
  margin-bottom: 0.5rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
`;

const OpportunityScore = styled.div`
  display: inline-flex;
  align-items: center;
  background: ${props => {
    const score = props.score;
    if (score >= 8) return '#10b981';
    if (score >= 6) return '#f59e0b';
    return '#ef4444';
  }};
  color: white;
  padding: 0.2rem 0.5rem;
  border-radius: 12px;
  font-size: 0.8rem;
  font-weight: 600;
`;

const TechAnalysis = styled.p`
  color: #555;
  font-size: 0.9rem;
  line-height: 1.5;
  margin-bottom: 1rem;
  font-style: italic;
`;

const IntegrationPossibilities = styled.div`
  margin-top: 1rem;
`;

const PossibilityItem = styled.div`
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 1rem;
  margin-bottom: 0.5rem;
  transition: all 0.3s ease;

  &:hover {
    border-color: #667eea;
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.1);
  }
`;

const PossibilityTitle = styled.h4`
  font-size: 0.95rem;
  font-weight: 600;
  color: #333;
  margin-bottom: 0.5rem;
`;

const PossibilityDescription = styled.p`
  font-size: 0.85rem;
  color: #666;
  line-height: 1.5;
  margin-bottom: 0.5rem;
`;

const PossibilityMeta = styled.div`
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
`;

const ImpactBadge = styled.span`
  font-size: 0.75rem;
  padding: 0.2rem 0.5rem;
  border-radius: 10px;
  background: #e0f2fe;
  color: #0369a1;
  font-weight: 500;
`;

const ComplexityBadge = styled.span`
  font-size: 0.75rem;
  padding: 0.2rem 0.5rem;
  border-radius: 10px;
  background: ${props => {
    switch(props.complexity) {
      case 'low': return '#dcfce7';
      case 'medium': return '#fef3c7';
      case 'high': return '#fee2e2';
      default: return '#f3f4f6';
    }
  }};
  color: ${props => {
    switch(props.complexity) {
      case 'low': return '#166534';
      case 'medium': return '#92400e';
      case 'high': return '#dc2626';
      default: return '#374151';
    }
  }};
  font-weight: 500;
`;

const StartWorkingButton = styled.button`
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  width: 100%;

  &:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
  }

  &:active {
    transform: translateY(0);
  }

  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
  }
`;

const ActionButtons = styled.div`
  display: flex;
  gap: 0.5rem;
  margin-top: 1rem;
`;

const ActionButton = styled.button`
  flex: 1;
  padding: 0.5rem;
  border: 1px solid #e5e7eb;
  background: white;
  border-radius: 6px;
  font-size: 0.85rem;
  cursor: pointer;
  transition: all 0.3s ease;

  &:hover {
    background: #f9fafb;
    border-color: #d1d5db;
  }

  &.like {
    color: #ef4444;
  }

  &.skip {
    color: #6b7280;
  }
`;

const FeedItem = ({ item }) => {
  const [isWorking, setIsWorking] = useState(false);

  const handleStartWorking = async (possibility) => {
    setIsWorking(true);
    
    try {
      // Open the work prompt modal
      if (window.openWorkPromptModal) {
        window.openWorkPromptModal(item, possibility);
      } else {
        toast.error('Modal not available');
      }
      
    } catch (error) {
      console.error('Error starting work:', error);
      toast.error('Failed to open work prompt');
    } finally {
      setIsWorking(false);
    }
  };

  const handleAction = async (actionType) => {
    try {
      await recordInteraction({
        news_item_id: item.id,
        action_type: actionType
      });
      
      if (actionType === 'like') {
        toast.success('Added to favorites!');
      }
    } catch (error) {
      console.error('Error recording interaction:', error);
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'Just now';
    const date = new Date(dateString);
    const now = new Date();
    const diffHours = Math.floor((now - date) / (1000 * 60 * 60));
    
    if (diffHours < 1) return 'Just now';
    if (diffHours < 24) return `${diffHours}h ago`;
    return date.toLocaleDateString();
  };

  return (
    <ItemContainer className="fade-in">
      <ItemHeader>
        <Title>{item.title}</Title>
        <SourceInfo>
          <Source>{item.source_name}</Source>
          {item.category && <Category>{item.category}</Category>}
          <span style={{ color: '#999', fontSize: '0.8rem', marginLeft: 'auto' }}>
            {formatDate(item.published_date)}
          </span>
        </SourceInfo>
      </ItemHeader>

      <Content>
        {item.content && item.content.length > 300 
          ? `${item.content.substring(0, 300)}...`
          : item.content || 'No preview available'
        }
      </Content>

      {item.ai_insights && (
        <AIInsightsSection>
          <InsightTitle>
            🤖 AI Analysis
            <OpportunityScore score={item.ai_insights.opportunity_score}>
              {item.ai_insights.opportunity_score}/10
            </OpportunityScore>
          </InsightTitle>
          
          {item.ai_insights.tech_analysis && (
            <TechAnalysis>
              "{item.ai_insights.tech_analysis}"
            </TechAnalysis>
          )}

          {item.ai_insights.integration_possibilities && 
           item.ai_insights.integration_possibilities.length > 0 && (
            <IntegrationPossibilities>
              <h4 style={{ 
                fontSize: '0.9rem', 
                marginBottom: '0.75rem', 
                color: '#333',
                fontWeight: '600'
              }}>
                💡 Integration Opportunities:
              </h4>
              
              {item.ai_insights.integration_possibilities.map((possibility, index) => (
                <PossibilityItem key={index}>
                  <PossibilityTitle>{possibility.title}</PossibilityTitle>
                  <PossibilityDescription>
                    {possibility.description}
                  </PossibilityDescription>
                  
                  <PossibilityMeta>
                    <ImpactBadge>
                      Impact: {possibility.potential_impact || 'High'}
                    </ImpactBadge>
                    <ComplexityBadge complexity={possibility.implementation_complexity}>
                      {possibility.implementation_complexity} complexity
                    </ComplexityBadge>
                  </PossibilityMeta>
                  
                  <StartWorkingButton
                    onClick={() => handleStartWorking(possibility)}
                    disabled={isWorking}
                    className="btn-hover"
                  >
                    {isWorking ? '⚡ Generating...' : '🚀 Start Working On It'}
                  </StartWorkingButton>
                </PossibilityItem>
              ))}
            </IntegrationPossibilities>
          )}
        </AIInsightsSection>
      )}

      <ActionButtons>
        <ActionButton 
          className="like" 
          onClick={() => handleAction('like')}
        >
          ❤️ Save
        </ActionButton>
        <ActionButton 
          className="skip" 
          onClick={() => handleAction('skip')}
        >
          ⏭️ Skip
        </ActionButton>
        <ActionButton 
          onClick={() => window.open(item.url, '_blank')}
        >
          🔗 Read More
        </ActionButton>
      </ActionButtons>
    </ItemContainer>
  );
};

export default FeedItem;
