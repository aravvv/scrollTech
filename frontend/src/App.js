import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';
import styled from 'styled-components';

import Feed from './components/Feed';
import Header from './components/Header';
import WorkPromptModal from './components/WorkPromptModal';
import { GlobalStyle } from './styles/GlobalStyle';

const AppContainer = styled.div`
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 0;
  margin: 0;
`;

const ContentContainer = styled.div`
  max-width: 600px;
  margin: 0 auto;
  background: white;
  min-height: 100vh;
  box-shadow: 0 0 20px rgba(0, 0, 0, 0.1);
`;

function App() {
  return (
    <Router>
      <GlobalStyle />
      <AppContainer>
        <ContentContainer>
          <Header />
          <Routes>
            <Route path="/" element={<Feed />} />
          </Routes>
          <WorkPromptModal />
          <ToastContainer
            position="top-right"
            autoClose={3000}
            hideProgressBar={false}
            newestOnTop={false}
            closeOnClick
            rtl={false}
            pauseOnFocusLoss
            draggable
            pauseOnHover
          />
        </ContentContainer>
      </AppContainer>
    </Router>
  );
}

export default App;
