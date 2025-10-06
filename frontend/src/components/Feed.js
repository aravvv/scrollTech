import React, { useState, useEffect } from 'react';
import InfiniteScroll from 'react-infinite-scroll-component';
import styled from 'styled-components';
import { toast } from 'react-toastify';

import FeedItem from './FeedItem';
import LoadingSpinner from './LoadingSpinner';
import { fetchFeed } from '../services/api';

const FeedContainer = styled.div`
  padding: 0;
  min-height: 100vh;
`;

const LoadingContainer = styled.div`
  display: flex;
  justify-content: center;
  align-items: center;
  height: 200px;
`;

const EmptyState = styled.div`
  text-align: center;
  padding: 3rem 1rem;
  color: #666;
`;

const EmptyIcon = styled.div`
  font-size: 3rem;
  margin-bottom: 1rem;
`;

const EmptyTitle = styled.h3`
  margin-bottom: 0.5rem;
  color: #333;
`;

const EmptyDescription = styled.p`
  color: #666;
  line-height: 1.5;
`;

const Feed = () => {
  const [items, setItems] = useState([]);
  const [hasMore, setHasMore] = useState(true);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [skip, setSkip] = useState(0);

  const LIMIT = 10;

  const loadFeed = async (reset = false) => {
    try {
      const currentSkip = reset ? 0 : skip;
      
      const response = await fetchFeed({
        skip: currentSkip,
        limit: LIMIT
      });

      if (response.data) {
        const newItems = response.data.items;
        
        if (reset) {
          setItems(newItems);
          setSkip(LIMIT);
        } else {
          setItems(prev => [...prev, ...newItems]);
          setSkip(prev => prev + LIMIT);
        }
        
        setHasMore(response.data.has_more);
        setError(null);
      }
    } catch (err) {
      console.error('Error loading feed:', err);
      setError('Failed to load feed. Please try again.');
      toast.error('Failed to load feed');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadFeed(true);
  }, []);

  const handleRefresh = () => {
    setLoading(true);
    setSkip(0);
    loadFeed(true);
  };

  if (loading && items.length === 0) {
    return (
      <FeedContainer>
        <LoadingContainer>
          <LoadingSpinner />
        </LoadingContainer>
      </FeedContainer>
    );
  }

  if (error && items.length === 0) {
    return (
      <FeedContainer>
        <EmptyState>
          <EmptyIcon>⚠️</EmptyIcon>
          <EmptyTitle>Something went wrong</EmptyTitle>
          <EmptyDescription>
            {error}
            <br />
            <button 
              onClick={handleRefresh}
              style={{
                marginTop: '1rem',
                padding: '0.5rem 1rem',
                background: '#667eea',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              Try Again
            </button>
          </EmptyDescription>
        </EmptyState>
      </FeedContainer>
    );
  }

  if (items.length === 0) {
    return (
      <FeedContainer>
        <EmptyState>
          <EmptyIcon>📰</EmptyIcon>
          <EmptyTitle>No tech news yet</EmptyTitle>
          <EmptyDescription>
            We're working on collecting the latest tech news and opportunities for you.
            <br />
            Check back soon!
          </EmptyDescription>
        </EmptyState>
      </FeedContainer>
    );
  }

  return (
    <FeedContainer>
      <InfiniteScroll
        dataLength={items.length}
        next={() => loadFeed(false)}
        hasMore={hasMore}
        loader={
          <LoadingContainer>
            <LoadingSpinner />
          </LoadingContainer>
        }
        refreshFunction={handleRefresh}
        pullDownToRefresh={true}
        pullDownToRefreshThreshold={50}
        pullDownToRefreshContent={
          <div style={{ textAlign: 'center', padding: '20px' }}>
            ↓ Pull down to refresh
          </div>
        }
        releaseToRefreshContent={
          <div style={{ textAlign: 'center', padding: '20px' }}>
            ↑ Release to refresh
          </div>
        }
        endMessage={
          <div style={{ 
            textAlign: 'center', 
            padding: '2rem', 
            color: '#666',
            borderTop: '1px solid #eee',
            margin: '1rem 0'
          }}>
            <p>🎉 You've seen all the latest tech opportunities!</p>
            <button 
              onClick={handleRefresh}
              style={{
                marginTop: '1rem',
                padding: '0.5rem 1rem',
                background: '#667eea',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              Refresh Feed
            </button>
          </div>
        }
      >
        {items.map((item, index) => (
          <FeedItem 
            key={`${item.id}-${index}`} 
            item={item} 
          />
        ))}
      </InfiniteScroll>
    </FeedContainer>
  );
};

export default Feed;
