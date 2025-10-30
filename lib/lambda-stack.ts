import { Stack, StackProps, Duration } from 'aws-cdk-lib';
import { Construct } from 'constructs';
import * as s3 from 'aws-cdk-lib/aws-s3';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import * as lambda from 'aws-cdk-lib/aws-lambda';

export interface LambdaStackProps extends StackProps {
  bucket: s3.Bucket;
  table: dynamodb.Table;
}

export class LambdaStack extends Stack {
  public readonly driverFn: lambda.Function;
  public readonly plottingFn: lambda.Function;

  constructor(scope: Construct, id: string, props: LambdaStackProps) {
    super(scope, id, props);

    const { bucket, table } = props;

    const driverRuntime = lambda.Runtime.PYTHON_3_11;
    const plottingRuntime = lambda.Runtime.PYTHON_3_9;

    // ---------------------- Plotting Lambda ----------------------
    this.plottingFn = new lambda.Function(this, 'PlottingLambda', {
      runtime: plottingRuntime,
      handler: 'plotting_lambda_function.lambda_handler',
      code: lambda.Code.fromAsset('lambda'),
      timeout: Duration.seconds(30),
      memorySize: 1024,
      environment: {
        BUCKET_NAME: bucket.bucketName,
        DDB_TABLE_NAME: table.tableName,
      },
      layers: [
        lambda.LayerVersion.fromLayerVersionArn(
          this,
          'MatplotlibLayer',
          'arn:aws:lambda:us-east-1:050530838138:layer:matplotlib-layer-fix:1'
        ),
      ],
    });

    bucket.grantWrite(this.plottingFn);
    table.grantReadData(this.plottingFn);

    // ---------------------- Driver Lambda ----------------------
    this.driverFn = new lambda.Function(this, 'DriverLambda', {
      runtime: driverRuntime,
      handler: 'driver_lambda_function.lambda_handler',
      code: lambda.Code.fromAsset('lambda'),
      timeout: Duration.seconds(60),
      memorySize: 512,
      environment: {
        BUCKET_NAME: bucket.bucketName,
        PLOTTING_FN_NAME: this.plottingFn.functionName,
      },
    });

    bucket.grantReadWrite(this.driverFn);
    this.plottingFn.grantInvoke(this.driverFn);
  }
}