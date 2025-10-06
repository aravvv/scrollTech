import React from 'react';
import styled from 'styled-components';

const HeaderContainer = styled.header`
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 1rem;
  text-align: center;
  position: sticky;
  top: 0;
  z-index: 100;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
`;

const Title = styled.h1`
  font-size: 1.8rem;
  font-weight: 700;
  margin: 0;
  letter-spacing: -0.5px;
`;

const Subtitle = styled.p`
  font-size: 0.9rem;
  margin: 0.5rem 0 0 0;
  opacity: 0.9;
  font-weight: 300;
`;

const Header = () => {
  return (
    <HeaderContainer>
      <Title>ScrollTech</Title>
      <Subtitle>AI-powered tech opportunities feed</Subtitle>
    </HeaderContainer>
  );
};

export default Header;
