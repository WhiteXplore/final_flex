import { Injectable } from '@nestjs/common';
import { CreateFinalGeneratedSpecialScheduledDto } from './dto/create-final_generated_special_scheduled.dto';
import { UpdateFinalGeneratedSpecialScheduledDto } from './dto/update-final_generated_special_scheduled.dto';

@Injectable()
export class FinalGeneratedSpecialScheduledService {
  create(
    createFinalGeneratedSpecialScheduledDto: CreateFinalGeneratedSpecialScheduledDto,
  ) {
    return 'This action adds a new finalGeneratedSpecialScheduled';
  }

  findAll() {
    return `This action returns all finalGeneratedSpecialScheduled`;
  }

  findOne(id: number) {
    return `This action returns a #${id} finalGeneratedSpecialScheduled`;
  }

  update(
    id: number,
    updateFinalGeneratedSpecialScheduledDto: UpdateFinalGeneratedSpecialScheduledDto,
  ) {
    return `This action updates a #${id} finalGeneratedSpecialScheduled`;
  }

  remove(id: number) {
    return `This action removes a #${id} finalGeneratedSpecialScheduled`;
  }
}
