import { Stack, StackProps, CfnOutput } from 'aws-cdk-lib';
import { Construct } from 'constructs';
import * as apigateway from 'aws-cdk-lib/aws-apigateway';
import * as lambda from 'aws-cdk-lib/aws-lambda';

export interface ApiStackProps extends StackProps {
  driverFn: lambda.Function;
  plotFn?: lambda.Function;
}

export class ApiStack extends Stack {
  public readonly api: apigateway.RestApi;

  constructor(scope: Construct, id: string, props: ApiStackProps) {
    super(scope, id, props);

    this.api = new apigateway.RestApi(this, 'RestApi', {
      deployOptions: { stageName: 'prod' },
    });

    // POST /trigger → driver
    const trigger = this.api.root.addResource('trigger');
    trigger.addMethod('POST', new apigateway.LambdaIntegration(props.driverFn));

    if (props.plotFn) {
      const plot = this.api.root.addResource('plot');
      plot.addMethod('GET', new apigateway.LambdaIntegration(props.plotFn));
    }

    new CfnOutput(this, 'ApiUrl', { value: this.api.url ?? 'NO_URL' });
  }
}