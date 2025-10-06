import React, { useState } from 'react';
import Modal from 'react-modal';
import styled from 'styled-components';
import { toast } from 'react-toastify';

import { startWorkingOnIt } from '../services/api';

const ModalContent = styled.div`
  padding: 2rem;
  max-height: 80vh;
  overflow-y: auto;
`;

const ModalHeader = styled.div`
  margin-bottom: 2rem;
  text-align: center;
`;

const ModalTitle = styled.h2`
  color: #333;
  margin-bottom: 0.5rem;
  font-size: 1.5rem;
`;

const ModalSubtitle = styled.p`
  color: #666;
  font-size: 0.9rem;
`;

const PromptContainer = styled.div`
  background: #f8fafc;
  border-radius: 8px;
  padding: 1.5rem;
  margin-bottom: 2rem;
  border: 1px solid #e2e8f0;
`;

const PromptText = styled.pre`
  white-space: pre-wrap;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 0.85rem;
  line-height: 1.6;
  color: #333;
  margin: 0;
  max-height: 400px;
  overflow-y: auto;
`;

const ButtonGroup = styled.div`
  display: flex;
  gap: 1rem;
  justify-content: center;
`;

const Button = styled.button`
  padding: 0.75rem 1.5rem;
  border-radius: 6px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  border: none;

  &:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  }

  &.primary {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
  }

  &.secondary {
    background: #f1f5f9;
    color: #475569;
    border: 1px solid #cbd5e1;
  }

  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
  }
`;

const LoadingSpinner = styled.div`
  display: inline-block;
  width: 20px;
  height: 20px;
  border: 2px solid #ffffff;
  border-radius: 50%;
  border-top-color: transparent;
  animation: spin 1s linear infinite;
  margin-right: 0.5rem;

  @keyframes spin {
    to { transform: rotate(360deg); }
  }
`;

// Set app element for accessibility
Modal.setAppElement('#root');

const WorkPromptModal = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [prompt, setPrompt] = useState('');
  const [loading, setLoading] = useState(false);
  const [selectedItem, setSelectedItem] = useState(null);
  const [selectedPossibility, setSelectedPossibility] = useState(null);

  const openModal = (item, possibility) => {
    setSelectedItem(item);
    setSelectedPossibility(possibility);
    setIsOpen(true);
    generatePrompt(item.id, possibility);
  };

  const closeModal = () => {
    setIsOpen(false);
    setPrompt('');
    setSelectedItem(null);
    setSelectedPossibility(null);
  };

  const generatePrompt = async (newsItemId, possibility) => {
    setLoading(true);
    try {
      const response = await startWorkingOnIt({
        news_item_id: newsItemId,
        selected_possibility: JSON.stringify(possibility)
      });

      if (response.data && response.data.prompt) {
        setPrompt(response.data.prompt);
      }
    } catch (error) {
      console.error('Error generating prompt:', error);
      toast.error('Failed to generate work prompt');
      closeModal();
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = async () => {
    try {
      await navigator.clipboard.writeText(prompt);
      toast.success('Prompt copied to clipboard!');
    } catch (error) {
      console.error('Failed to copy:', error);
      toast.error('Failed to copy to clipboard');
    }
  };

  const modalStyles = {
    overlay: {
      backgroundColor: 'rgba(0, 0, 0, 0.5)',
      zIndex: 1000
    },
    content: {
      top: '50%',
      left: '50%',
      right: 'auto',
      bottom: 'auto',
      marginRight: '-50%',
      transform: 'translate(-50%, -50%)',
      maxWidth: '90vw',
      width: '800px',
      maxHeight: '90vh',
      padding: 0,
      border: 'none',
      borderRadius: '12px',
      boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)'
    }
  };

  // Expose the openModal function globally so FeedItem can use it
  React.useEffect(() => {
    window.openWorkPromptModal = openModal;
    return () => {
      delete window.openWorkPromptModal;
    };
  }, []);

  return (
    <Modal
      isOpen={isOpen}
      onRequestClose={closeModal}
      style={modalStyles}
      contentLabel="Work Prompt Modal"
    >
      <ModalContent>
        <ModalHeader>
          <ModalTitle>🚀 Your Project Brief</ModalTitle>
          <ModalSubtitle>
            {selectedPossibility && `Ready to work on: ${selectedPossibility.title}`}
          </ModalSubtitle>
        </ModalHeader>

        {loading ? (
          <div style={{ textAlign: 'center', padding: '3rem' }}>
            <LoadingSpinner />
            <p style={{ color: '#666', marginTop: '1rem' }}>
              Generating your personalized project brief...
            </p>
          </div>
        ) : prompt ? (
          <>
            <PromptContainer>
              <PromptText>{prompt}</PromptText>
            </PromptContainer>

            <ButtonGroup>
              <Button className="primary" onClick={copyToClipboard}>
                📋 Copy Prompt
              </Button>
              <Button 
                className="primary" 
                onClick={() => {
                  copyToClipboard();
                  window.open('https://chat.openai.com', '_blank');
                }}
              >
                🤖 Open in ChatGPT
              </Button>
              <Button className="secondary" onClick={closeModal}>
                Close
              </Button>
            </ButtonGroup>
          </>
        ) : (
          <div style={{ textAlign: 'center', padding: '3rem' }}>
            <p style={{ color: '#666' }}>
              Failed to generate prompt. Please try again.
            </p>
            <ButtonGroup style={{ marginTop: '1rem' }}>
              <Button className="secondary" onClick={closeModal}>
                Close
              </Button>
            </ButtonGroup>
          </div>
        )}
      </ModalContent>
    </Modal>
  );
};

export default WorkPromptModal;
