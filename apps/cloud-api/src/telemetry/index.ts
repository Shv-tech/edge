import { APIGatewayProxyEvent, APIGatewayProxyResult } from 'aws-lambda';
import { TelemetryPayload } from 'shared-types/src/payloads';

export const handler = async (event: APIGatewayProxyEvent): Promise<APIGatewayProxyResult> => {
  try {
    if (!event.body) throw new Error("Empty payload");
    
    const data: TelemetryPayload = JSON.parse(event.body);

    // Validate normalized data
    if (data.avgInferenceTimeMs > 50) {
      console.warn(`High latency detected on user ${data.userId}: ${data.avgInferenceTimeMs}ms`);
    }

    // TODO: Forward payload to AWS Kinesis or SQS for asynchronous batch processing

    return {
      statusCode: 202,
      body: JSON.stringify({ status: 'Ingested' }),
    };
  } catch (error) {
    return {
      statusCode: 400,
      body: JSON.stringify({ error: 'Invalid schema' }),
    };
  }
};