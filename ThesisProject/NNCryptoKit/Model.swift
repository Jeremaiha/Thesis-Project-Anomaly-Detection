//
//  Model.swift
//  ThesisProject
//
//  Created by German Shiklov on 17/11/2019.
//  Copyright © 2019 German Shiklov. All rights reserved.
//


/*  Notes for NN
    - Fully-connected layers are powerful but require substantial amounts of memory for a large network. An alternative to fully-connected layers are “convolutional” layers. Convolutional layers operate much like their counterparts in computer graphics, by sliding a parameterized convolution window across their input. The number of parameters in this window is much smaller than in an equivalent fully-connected layer. Convolutional layers are useful for applying the same function(s) at every point in an input.
 
 */
import MetalPerformanceShaders
import Accelerate

//import Forge
//import TensorFlow
//import Python


class CryptoNet {
    
    public typealias PredictionType = CryptoNet.Prediction
    
    let device: MTLDevice
    var graph: MPSNNGraph?
    var commandQueue: MTLCommandQueue? // a command queue should live a long side with the application. (TODO: refactor)
    
    struct Prediction {
        let classIndex: Int
        let score: Float
        let rect: CGRect
    }
    
    let configProvider: ConfigProvider
    
    public let messageLength: Int
    public let keyLength: Int
    public let batchSize: Int
    public let epochs: Int
    public let learningRate: Float
    public let N: Int
    
    var fc: MPSCNNFullyConnected?
    
  

   
    public init(device: MTLDevice, inflightBuffers: Int) {
        self.configProvider = ConfigProvider()
        self.messageLength = self.configProvider.messageLength
        self.keyLength = self.configProvider.keyLength
        self.batchSize = self.configProvider.batchSize
        self.epochs = self.configProvider.epochCount
        self.learningRate = 0
        self.N = 0
        
        self.device = device
        // Note: YOLO expects the input pixels to be in the range 0-1. Our input
        // texture most likely has pixels with values 0-255. However, since Forge
        // uses .float16 as the channel format the Resize layer will automatically
        // convert the pixels to be between 0 and 1.
        self.commandQueue = device.makeCommandQueue()

//        self.keyInput = Input()
        self.graph = nil
        createAliceNetworkPure()
//        self.getMatrixMultiplyNode(length: 64)
//        self.buildModel()
        
    }
    
    func matmyl() {/*
        // Matmul
        let arrayA: [Float] = [1.2, 2.3, 3.4, 4.5]
        let arrayB: [Float] = [2, 3, 4, 5]
        let rowsA = 3
        let columnsA = 3
        let rowsC = 3
        let columnsC = 3
        guard let commandQueue = self.commandQueue else { return }
        guard let bufferA = self.device.makeBuffer(bytes: arrayA,
                                              length: rowsA * columnsA * MemoryLayout<Float>.stride,
                                              options: []) else { return }
        
        guard let bufferB = self.device.makeBuffer(bytes: arrayB,
                                                   length: rowsB * MemoryLayout<Float>.stride,
                                                   options: []) else { return }
        
        guard let bufferC = self.device.makeBuffer(bytes: arrayA,
                                                   length: rowsC * MemoryLayout<Float>.stride,
                                                   options: []) else { return }
        
        let rowBytesA = MPSMatrixDescriptor.rowBytes(fromColumns: columnsA,
                                                     dataType: .float32)
        let rowBytesB = MPSMatrixDescriptor.rowBytes(fromColumns: columnsA,
                                                     dataType: .float32)
        
//        let bufferA = device.makeBuffer(length: rowsA * rowBytesA, options: [])
        let padding = columnsA * MemoryLayout<Float>.stride - rowBytesA
        
        let descA = MPSMatrixDescriptor(dimensions: rowsA, columns: columnsA,
                                        rowBytes: columnsA * MemoryLayout<Float>.stride,
                                        dataType: .float32)
        let descB = MPSMatrixDescriptor(dimensions: rowsA, columns: columnsA,
                                        rowBytes: columnsA * MemoryLayout<Float>.stride,
                                        dataType: .float32)
        
        let descC = MPSMatrixDescriptor(dimensions: rowsA, columns: columnsA,
                                        rowBytes: columnsA * MemoryLayout<Float>.stride,
                                        dataType: .float32)
        
        let matrixA = MPSMatrix(buffer: bufferA, descriptor: descA)
        let matrixB = MPSMatrix(buffer: bufferB, descriptor: descB)
        var matrixC = MPSMatrix(buffer: bufferC, descriptor: descC)
        // alpha: 1 and beta: 0, does the multiply of A and B, but not the add-up with C.
        let matrixMultiplication = MPSMatrixMultiplication(device: device,
                                                            transposeLeft: false, transposeRight: false,
                                                            resultRows: rowsC, resultColumns: columnsC,
                                                            interiorColumns: columnsA, alpha: 1, beta: 0)
        
        
        guard let commandBuffer = commandQueue.makeCommandBuffer() else { return }
       
        matrixMultiplication.encode(commandBuffer: commandBuffer,
                                    leftMatrix: matrixA, rightMatrix: matrixB, resultMatrix: matrixC)
        commandBuffer.commit()
        
        // Encoding the data into an array of floats.
        let rawPointer = matrixC.data.contents()
        let count = matrixC.rows * matrixC.columns
        let typedPointer = rawPointer.bindMemory(to: Float.self, capacity: count)
        let bufferedPointer = UnsafeBufferPointer(start: typedPointer, count: count)
        
        for i in 0..<10 {
            print(bufferedPointer[i])
        }
        */
    }

    public func encode(commandBuffer: MTLCommandBuffer, texture: MTLTexture, inflightIndex: Int) {
        
    }
    
    func buildModel() {
        
        // Weights for fully connected layers
        
        
        // Placeholder variables for Message and Key
//        let message = MPSNNImageNode(handle: nil)
//        let key = MPSNNImageNode(handle: nil)
//
//        let myPlaceholder = GSNNBinaryGradientStateNode(self.messageLength)
        
        
        
        // Alice's Network
        
        
    }
    
    func oneDConvolution() {
        
    }
    
    func innerHiddenLayer(for sourceImageNode: inout MPSNNImageNode) -> MPSNNImageNode {
        let reluNeuronDescriptor = MPSNNNeuronDescriptor.cnnNeuronDescriptor(with: .reLU)
        
        // Where `sourceImageNode` is actually the 1d convolved vector.
        let reluNeuronNode = MPSCNNNeuronReLUNode(source: sourceImageNode, descriptor: reluNeuronDescriptor)
        
        return reluNeuronNode.resultImage
    }
    
    func createAliceNetworkPure() {
        guard let commandQueue = self.commandQueue else { return }
        
        let sumOfInput = self.messageLength + self.keyLength
        let inputSize = sumOfInput
        let outputSize = self.messageLength * 2
        
        // Network Architecture
        let layerDataSource = NNDataSource("Alice", 1, 1, inputSize, outputSize, useLeaky: false)
        let hiddenLayerDataSource = HiddenLayerDataSource("h0", data: self.configProvider.filters[0], inputSize, outputSize)
        
        let inputImageNode = MPSNNImageNode(handle: nil)
        let cnnNode = MPSCNNConvolutionNode(source: inputImageNode, weights: layerDataSource)
        var hiddenLayerOutput = cnnNode.resultImage
        // 1d - convolution
        
        
        let h0 = MPSCNNConvolutionNode(source: innerHiddenLayer(for: &hiddenLayerOutput), weights: hiddenLayerDataSource)
        // does cnnNode.resultImage needs to be equal to (vector *conv* filter[i]) ?
        
//        let filter0 = MPSNDArrayDescriptor(dataType: .float16, shape: self.configProvider.filters.first as [NSNumber]? ?? [] as [NSNumber])
        // maybe we need all 4 hidden layers as the weight matrix, and then convolve them together.
        
        
        guard let graph = MPSNNGraph(device: self.device, resultImage: cnnNode.resultImage, resultImageIsNeeded: true) else { return }
        self.graph = graph
        
        print(graph.debugDescription)
        
        
        // Create input ->
        let inputTensorDescriptor = MPSImageDescriptor(channelFormat: .float32, width: 1, height: 1, featureChannels: inputSize)
        let inputTensor = MPSImage(device: self.device, imageDescriptor: inputTensorDescriptor)
//        let arrayB = UtilsProvider.shared.initRandomWeights(inputSize)
        let arrayB = UtilsProvider.shared.initXavierWeights_Sigmoid(inputSize)
        
        arrayB.withUnsafeBufferPointer { ptr in
            for i in 0..<inputTensor.texture.arrayLength {
                let region = MTLRegion(origin: MTLOriginMake(0, 0, 0), size: MTLSizeMake(1, 1, 1))
                inputTensor.texture.replace(region: region, mipmapLevel: 0, slice: i, withBytes: ptr.baseAddress!.advanced(by: i*4), bytesPerRow: MemoryLayout<Float>.stride * 4, bytesPerImage: 0)
            }
        }
        
        //  self.alice_output = tf.squeeze(conv_layer(self.alice_hidden, "alice"))
        
        // Predict input
        self.graph?.executeAsync(withSourceImages: [inputTensor]) { (outputImage: MPSImage?, error: Error?) in
            if error == nil {
                print("No error?")
                guard let outputImage = outputImage else { return }
                print("We got an output image!")
                // Convert the output of the fully-connected layer from MPSImage to Floats.
                
                let fcResults = outputImage.toFloatArray()
                print(fcResults)
            }
        }
        
    }
    
    // Inner Convolution Layer
    private func innerConvolutionLayer(hiddenLayerOutput: MPSNNImageNode, name: String) {
        
        let layerDataSource = NNDataSource(name + "", 3, 1, 32, 32, useLeaky: false)
        let h0 = MPSCNNConvolutionNode(source: hiddenLayerOutput, weights: layerDataSource)
        
//        let filter0 = MPSNDArrayDescriptor(dataType: .float16, shape: self.configProvider.filters.first as [NSNumber]? ?? [] as [NSNumber])
        
    }
    
    // Network implementation with Forge
    //
 
    
}

@available(iOS 13, *)
private extension CryptoNet {
    
    func getMatrixMultiplyNode(length: Int) -> MPSImage? {
        return nil
    }
    
}


class GSNNBinaryGradientStateNode : MPSNNBinaryGradientStateNode {
    
    var length: Int
    
    init(_ dimension: Int) {
        self.length = dimension
        
    }
    
    
}

