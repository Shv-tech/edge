import { APIGatewayProxyEvent, APIGatewayProxyResult } from 'aws-lambda';
import * as jwt from 'jsonwebtoken';

const JWT_SECRET = process.env.JWT_SECRET || 'fallback-dev-secret';

interface AuthResponse {
  isValid: boolean;
  userId?: string;
  tier?: string;
}

export const handler = async (event: APIGatewayProxyEvent): Promise<APIGatewayProxyResult> => {
  try {
    // Extract Bearer token from headers
    const authHeader = event.headers.authorization || event.headers.Authorization;
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      return formatResponse(401, { isValid: false, error: 'Missing or invalid token format' });
    }

    const token = authHeader.split(' ')[1];

    // Verify token cryptographically
    const decoded = jwt.verify(token, JWT_SECRET) as jwt.JwtPayload;

    if (!decoded.sub) {
      throw new Error('Invalid token payload');
    }

    const response: AuthResponse = {
      isValid: true,
      userId: decoded.sub,
      tier: decoded.tier || 'basic',
    };

    return formatResponse(200, response);
  } catch (error) {
    console.error('Auth failure:', error);
    return formatResponse(403, { isValid: false, error: 'Token expired or invalid' });
  }
};

const formatResponse = (statusCode: number, body: any): APIGatewayProxyResult => ({
  statusCode,
  headers: {
    'Content-Type': 'application/json',
    'Access-Control-Allow-Origin': '*', // Restrict to your domain in strict prod
  },
  body: JSON.stringify(body),
});